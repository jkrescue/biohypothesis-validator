---
name: biohypothesis-validator
description: Validate biomedical hypotheses using PubMed literature + NVIDIA BioNeMo NIM. Given a hypothesis, searches PubMed for evidence, optionally runs BioNeMo models (ESMFold/DiffDock/MolMIM), and returns a SUPPORTED/OPPOSED/UNCERTAIN verdict as a Markdown report. Use when asked to: validate hypothesis / 验证假说 / search biomedical literature / check drug-target interaction / 文献检索.
metadata: {"openclaw": {"emoji": "🔬", "requires": {"bins": ["python3"], "env": ["NVIDIA_API_KEY"]}, "primaryEnv": "NVIDIA_API_KEY"}}
---

# BioHypothesis Validator

## What this skill does

Given a biomedical hypothesis in natural language, this skill:

1. Searches **PubMed** for the most relevant scientific papers
2. Optionally calls **NVIDIA BioNeMo NIM** when the hypothesis contains protein sequences or SMILES strings (ESMFold / DiffDock / MolMIM)
3. Uses an LLM to synthesize the evidence
4. Returns a structured **Markdown report** with a `SUPPORTED / OPPOSED / UNCERTAIN` verdict

## Usage

When the user asks to validate a biomedical hypothesis, run:

```bash
python3 ~/.openclaw/skills/biohypothesis-validator/scripts/query.py "{{user_hypothesis}}"
```

Replace `{{user_hypothesis}}` with the exact hypothesis text from the user.

## Output format

The script returns a Markdown report:

```
## 假说验证报告
**假说：** ...

### 🔬 结论：SUPPORTED（置信度：High）
> one-sentence summary

### 📄 文献证据（N 篇）
| # | 标题 | 年份 | 关键发现 |
...

### 📝 综合分析
...

### 参考文献
...
```

## Examples

- "Validate: BRCA1 mutations increase breast cancer risk"
- "验证假说：二甲双胍对结直肠癌有预防作用"
- "Is there evidence that Aspirin reduces colorectal cancer risk?"
- "检索文献：EGFR突变与肺癌靶向治疗的关系"

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `NVIDIA_API_KEY` | Yes (cloud mode) | From build.nvidia.com |
| `LLM_PROVIDER` | No | `nvidia` (default) or `ollama` |
| `LLM_MODEL` | No | Model name (default: `meta/llama-3.1-70b-instruct` or `llama3`) |
| `OLLAMA_BASE_URL` | No | Ollama server URL (default: `http://localhost:11434/v1`) |
| `PUBMED_API_KEY` | No | NCBI API key, increases rate limit |

## Setup

Run the install script once:

```bash
bash ~/.openclaw/skills/biohypothesis-validator/scripts/install.sh
```

Or install manually:

```bash
pip3 install openai httpx python-dotenv requests lxml
```
