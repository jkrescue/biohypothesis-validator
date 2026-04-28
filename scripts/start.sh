#!/usr/bin/env bash
# Start BioHypothesis Validator service
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$SCRIPT_DIR"

# Install deps if venv not present
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
  .venv/bin/pip install --quiet -r requirements.txt
fi

# Copy env if not exists
if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  cp .env.example .env
  echo "⚠️  Please fill in NVIDIA_API_KEY in .env before proceeding."
  exit 1
fi

.venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000
