#!/usr/bin/env python3
"""
Entry point called by OpenClaw skill.
Usage: python3 query.py "your hypothesis here"
"""

import sys
import os

# Add skill root to path so we can import agent/tools
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SKILL_DIR)

# Load .env from skill directory if present
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(SKILL_DIR, ".env"))
except ImportError:
    pass

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 query.py \"<hypothesis>\"", file=sys.stderr)
        sys.exit(1)

    hypothesis = " ".join(sys.argv[1:])

    try:
        from agent.hypothesis_agent import run_agent
        result = run_agent(hypothesis)
        print(result)
    except ImportError as e:
        print(f"⚠️  Missing dependency: {e}", file=sys.stderr)
        print("Run: bash scripts/install.sh", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
