"""Hypothesis validation agent — sequential pipeline (reliable, no infinite loops)."""

import os
import re
from dotenv import load_dotenv

load_dotenv()

import httpx
from openai import OpenAI

from tools.pubmed_tool import search_pubmed_sync
from tools.bionemo_tool import (
    predict_protein_structure,
    dock_ligand_to_protein,
    get_molecule_properties,
)

_client: OpenAI | None = None

# ── LLM backend config ────────────────────────────────────────────────────────
# LLM_PROVIDER=nvidia  → NVIDIA NIM cloud (default)
# LLM_PROVIDER=ollama  → local Ollama (http://localhost:11434/v1)

_PROVIDER = os.getenv("LLM_PROVIDER", "nvidia").lower()

_BACKENDS = {
    "nvidia": {
        "base_url": lambda: os.getenv("NVIDIA_NIM_BASE_URL", "https://integrate.api.nvidia.com/v1"),
        "api_key":  lambda: os.getenv("NVIDIA_API_KEY", ""),
        "model":    lambda: os.getenv("LLM_MODEL", "meta/llama-3.1-70b-instruct"),
        # bypass local HTTP proxy — NVIDIA cloud rejects large payloads through it
        "http_client": lambda: httpx.Client(trust_env=False, timeout=120.0),
    },
    "ollama": {
        "base_url": lambda: os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
        "api_key":  lambda: os.getenv("OLLAMA_API_KEY", "ollama"),
        "model":    lambda: os.getenv("LLM_MODEL", "llama3"),
        # localhost — respect proxy env so VPN/tunnels still work if needed
        "http_client": lambda: httpx.Client(timeout=120.0),
    },
}


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        cfg = _BACKENDS.get(_PROVIDER, _BACKENDS["nvidia"])
        _client = OpenAI(
            base_url=cfg["base_url"](),
            api_key=cfg["api_key"](),
            http_client=cfg["http_client"](),
        )
    return _client


def _get_model() -> str:
    cfg = _BACKENDS.get(_PROVIDER, _BACKENDS["nvidia"])
    return cfg["model"]()


def _llm(system: str, user: str, max_tokens: int = 4096) -> str:
    resp = _get_client().chat.completions.create(
        model=_get_model(),
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=0.2,
        max_tokens=max_tokens,
    )
    return resp.choices[0].message.content


# ── Step 1: extract PubMed query + detect entities ───────────────────────────

def _extract_entities(hypothesis: str) -> dict:
    """Ask LLM to parse the hypothesis and return structured entities as JSON."""
    system = (
        "You are a biomedical NLP assistant. Extract entities from the hypothesis. "
        "Return ONLY valid JSON with keys: "
        "pubmed_query (best PubMed search string), "
        "protein_sequence (amino acid sequence if present, else null), "
        "smiles (SMILES string if present, else null), "
        "has_binding_claim (true if hypothesis claims drug binds to a target, else false)."
    )
    raw = _llm(system, hypothesis, max_tokens=300)
    # Extract JSON from response
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if not match:
        return {"pubmed_query": hypothesis[:200], "protein_sequence": None,
                "smiles": None, "has_binding_claim": False}
    try:
        import json
        return json.loads(match.group())
    except Exception:
        return {"pubmed_query": hypothesis[:200], "protein_sequence": None,
                "smiles": None, "has_binding_claim": False}


# ── Step 2-3: gather evidence ─────────────────────────────────────────────────

def _gather_evidence(hypothesis: str) -> dict:
    entities = _extract_entities(hypothesis)

    # PubMed (always)
    papers = search_pubmed_sync(entities.get("pubmed_query", hypothesis), max_results=5)

    # BioNeMo tools (conditional, at most one call)
    bionemo_result = ""
    protein_seq = entities.get("protein_sequence")
    smiles = entities.get("smiles")
    has_binding = entities.get("has_binding_claim", False)

    if protein_seq and not smiles:
        bionemo_result = predict_protein_structure.invoke({"sequence": protein_seq})
    elif smiles and has_binding and protein_seq:
        # need PDB for docking — skip if we don't have it; use MolMIM instead
        bionemo_result = get_molecule_properties.invoke({"smiles": smiles})
    elif smiles:
        bionemo_result = get_molecule_properties.invoke({"smiles": smiles})

    return {"entities": entities, "papers": papers, "bionemo_result": bionemo_result}


# ── Step 4: synthesize verdict + format Markdown report ──────────────────────

def _synthesize(hypothesis: str, evidence: dict) -> str:
    papers = evidence["papers"]
    bionemo = evidence["bionemo_result"]

    papers_text = ""
    for i, p in enumerate(papers, 1):
        authors = "; ".join(p["authors"])
        papers_text += (
            f"[{i}] PMID:{p['pmid']} ({p['year']}) {p['title']}\n"
            f"    {p['abstract']}\n\n"
        )

    bionemo_section = f"\n\nBioNeMo computational result:\n{bionemo}" if bionemo else ""

    system = """You are a senior biomedical scientist writing a hypothesis validation report.
Based on the provided literature and optional computational evidence, produce a structured Markdown report.

Your report MUST follow this exact format:

## 假说验证报告

**假说：** {HYPOTHESIS}

---

### 🔬 结论：[SUPPORTED / OPPOSED / UNCERTAIN]（置信度：[High / Medium / Low]）

> {one-sentence summary}

---

### 📄 文献证据（{N} 篇）

| # | 标题 | 年份 | 关键发现 |
|---|------|------|---------|
| 1 | ... | ... | ... |

---

### 🧬 计算验证

{Include this section only if BioNeMo results are present, otherwise omit}

---

### 📝 综合分析

{2-3 paragraphs: what the evidence shows, limitations, conclusion}

---

### 参考文献

{numbered list: PMID:xxxxx Title (Year)}

Write the report in the same language as the hypothesis."""

    user = (
        f"Hypothesis: {hypothesis}\n\n"
        f"Literature evidence:\n{papers_text}"
        f"{bionemo_section}"
    )

    return _llm(system, user, max_tokens=2048)


# ── Public API ────────────────────────────────────────────────────────────────

def run_agent(hypothesis: str) -> str:
    """Validate a biomedical hypothesis. Returns a Markdown report string."""
    evidence = _gather_evidence(hypothesis)
    return _synthesize(hypothesis, evidence)


if __name__ == "__main__":
    import sys
    hyp = sys.argv[1] if len(sys.argv) > 1 else "BRCA1 mutations increase breast cancer risk"
    print(run_agent(hyp))
