---
name: biohypothesis-validator
description: >
  Validate biomedical hypotheses using NVIDIA BioNeMo NIM + PubMed literature.
  Given a hypothesis in natural language (may include protein names, drug names,
  SMILES, or gene names), the agent searches PubMed for supporting/opposing
  evidence, optionally runs BioNeMo NIM models (ESMFold, DiffDock, MolMIM) for
  computational validation, and returns a structured Markdown report with a
  SUPPORTED / OPPOSED / UNCERTAIN verdict.
  Use when the user wants to: validate a biomedical hypothesis / 验证假说,
  search biomedical literature / 文献检索, check drug-target interaction,
  predict protein structure, or get a quick evidence summary on a research question.
triggers:
  - "验证假说"
  - "validate hypothesis"
  - "文献检索"
  - "literature search"
  - "check if"
  - "does [drug/protein] ..."
  - "is there evidence that"
endpoint: http://localhost:8000/v1/chat/completions
---

# BioHypothesis Validator

## What it does

Given a biomedical hypothesis, this skill:

1. Searches **PubMed** (NCBI E-utilities) for relevant scientific papers
2. Calls **NVIDIA BioNeMo NIM** for computational analysis when applicable:
   - **ESMFold** — protein structure prediction from amino acid sequence
   - **DiffDock** — drug-protein binding pose prediction
   - **MolMIM** — molecular similarity and generation
3. Uses **NVIDIA NIM LLM** (Llama 3.1) to synthesize evidence
4. Returns a structured **Markdown report** with verdict and references

## Output format

```markdown
## 假说验证报告
**假说：** ...

### 🔬 结论：SUPPORTED（置信度：High）
### 📄 文献证据（N 篇）
| # | 标题 | 年份 | 关键发现 |
...
### 🧬 计算验证（如适用）
### 📝 综合分析
### 参考文献
```

## Setup

### Local (development)

```bash
cd biohypothesis-validator
cp .env.example .env
# Fill in NVIDIA_API_KEY in .env
bash scripts/start.sh
```

### Docker

```bash
docker compose up --build
```

Service runs on `http://localhost:8000`.

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/chat` | POST | Simple `{"message": "..."}` → `{"content": "..."}` |
| `/v1/chat/completions` | POST | OpenAI-compatible (used by OpenClaw) |
| `/health` | GET | Health check |

## Requirements

- Python 3.11+ (local) or Docker
- `NVIDIA_API_KEY` from [build.nvidia.com](https://build.nvidia.com)
- Internet access (PubMed API + NVIDIA NIM cloud)
