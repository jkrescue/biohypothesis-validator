#!/usr/bin/env bash
# Install BioHypothesis Validator as an OpenClaw skill
# Usage: bash scripts/install.sh
set -e

SKILL_NAME="biohypothesis-validator"
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
OPENCLAW_SKILLS="${HOME}/.openclaw/skills"
TARGET="${OPENCLAW_SKILLS}/${SKILL_NAME}"

echo "=== BioHypothesis Validator — OpenClaw Skill Installer ==="
echo ""

# 1. Install Python dependencies
echo "▶ Installing Python dependencies..."
pip3 install --quiet openai httpx python-dotenv requests lxml
echo "  ✓ Dependencies installed"

# 2. Create OpenClaw skills directory
mkdir -p "${OPENCLAW_SKILLS}"

# 3. Symlink or copy skill into OpenClaw skills dir
if [ -L "${TARGET}" ]; then
  echo "▶ Updating existing symlink..."
  rm "${TARGET}"
fi

if [ -d "${TARGET}" ] && [ ! -L "${TARGET}" ]; then
  echo "▶ Removing old skill copy..."
  rm -rf "${TARGET}"
fi

ln -s "${SKILL_DIR}" "${TARGET}"
echo "  ✓ Skill linked: ${TARGET} → ${SKILL_DIR}"

# 4. Set up .env if not already present
ENV_FILE="${SKILL_DIR}/.env"
if [ ! -f "${ENV_FILE}" ]; then
  cp "${SKILL_DIR}/.env.example" "${ENV_FILE}"
  echo ""
  echo "  ⚠️  Created .env from template. Please edit it:"
  echo "      ${ENV_FILE}"
  echo ""
  echo "  For NVIDIA NIM (cloud):"
  echo "      LLM_PROVIDER=nvidia"
  echo "      NVIDIA_API_KEY=nvapi-..."
  echo ""
  echo "  For Ollama (local):"
  echo "      LLM_PROVIDER=ollama"
  echo "      LLM_MODEL=llama3  (or any model you have pulled)"
else
  echo "  ✓ .env already exists"
fi

echo ""
echo "=== Installation complete ==="
echo ""
echo "Test the skill:"
echo "  python3 ${TARGET}/scripts/query.py \"BRCA1 mutations increase breast cancer risk\""
echo ""
echo "In OpenClaw, ask:"
echo "  validate hypothesis: <your hypothesis>"
echo "  验证假说：<your hypothesis>"
