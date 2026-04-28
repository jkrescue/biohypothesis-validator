# BioHypothesis Validator

Validate biomedical hypotheses using **PubMed** literature search + **NVIDIA BioNeMo NIM** computational analysis + an LLM synthesizer.

Given a natural-language hypothesis, the agent:
1. Searches PubMed for the most relevant papers
2. Optionally calls BioNeMo NIM (ESMFold / DiffDock / MolMIM) when the hypothesis contains protein sequences or SMILES
3. Returns a structured **Markdown report** with a `SUPPORTED / OPPOSED / UNCERTAIN` verdict

Designed to run as an **OpenClaw Skill** — the `/v1/chat/completions` endpoint is OpenAI-compatible.

---

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/<your-username>/biohypothesis-validator.git
cd biohypothesis-validator

python3.12 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env — choose LLM_PROVIDER and fill in the corresponding keys
```

### 3. Run

```bash
# Option A — command line
python -m agent.hypothesis_agent "Metformin reduces colorectal cancer incidence in diabetic patients"

# Option B — API server
bash scripts/start.sh
# then POST to http://localhost:8000/chat
```

---

## LLM Providers

### NVIDIA NIM (cloud, default)

Best quality. Requires a free API key from [build.nvidia.com](https://build.nvidia.com).

```env
LLM_PROVIDER=nvidia
NVIDIA_API_KEY=nvapi-...
LLM_MODEL=meta/llama-3.1-70b-instruct
```

### Ollama (local, no API key needed)

Run entirely offline. Requires [Ollama](https://ollama.com) installed and a model pulled.

```bash
# Install Ollama: https://ollama.com/download
ollama pull llama3          # or: mistral, qwen2.5, deepseek-r1, gemma3, etc.
ollama serve                # starts on http://localhost:11434
```

```env
LLM_PROVIDER=ollama
LLM_MODEL=llama3            # must match the pulled model name
# OLLAMA_BASE_URL=http://localhost:11434/v1   # default, change if remote
```

> **Tip:** For better reasoning quality, use `qwen2.5:14b` or `deepseek-r1:14b` if your machine has enough VRAM.

---

## API Endpoints

| Endpoint | Method | Body | Description |
|----------|--------|------|-------------|
| `/health` | GET | — | Health check |
| `/chat` | POST | `{"message": "..."}` | Simple interface |
| `/v1/chat/completions` | POST | OpenAI format | For OpenClaw / any OpenAI client |

### Example

```bash
# Start the server
bash scripts/start.sh

# Send a hypothesis
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "BRCA1 mutations increase breast cancer risk"}'
```

### OpenAI-compatible (OpenClaw)

```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "Aspirin reduces colorectal cancer risk"}]
  }'
```

---

## Docker

```bash
# Build and run
docker compose up --build

# With Ollama on the host machine
# Set OLLAMA_BASE_URL=http://host.docker.internal:11434/v1 in .env
docker compose up --build
```

---

## OpenClaw Skill Integration

Register this service as an OpenClaw Skill:

- **Endpoint:** `http://<your-host>:8000/v1/chat/completions`
- **Skill file:** `SKILL.md` (included)
- **Trigger phrases:** 验证假说 / validate hypothesis / literature search / does X affect Y

---

## Supported Hypothesis Types

| Type | Example |
|------|---------|
| Text only | `"BRCA1 mutations increase breast cancer risk"` |
| Drug claim | `"Metformin reduces colorectal cancer incidence"` |
| With protein sequence | `"The sequence MKTII... forms a stable helix"` |
| With SMILES | `"Aspirin (CC(=O)Oc1ccccc1C(=O)O) inhibits COX-2"` |

---

## Architecture

```
User input (hypothesis)
        │
        ▼
  Entity Extractor (LLM)
  → PubMed query terms
  → protein sequence? SMILES?
        │
   ┌────┴────┐
   ▼         ▼
PubMed     BioNeMo NIM (optional)
E-utils    ESMFold / DiffDock / MolMIM
   │         │
   └────┬────┘
        ▼
  Synthesizer (LLM)
  → Markdown report
  → SUPPORTED / OPPOSED / UNCERTAIN
```

---

## Requirements

- Python 3.11 or 3.12
- For NVIDIA mode: `NVIDIA_API_KEY` from [build.nvidia.com](https://build.nvidia.com)
- For Ollama mode: [Ollama](https://ollama.com) running locally (or on a reachable host)
- PubMed API key optional (free, increases rate limit)

---

## License

MIT
