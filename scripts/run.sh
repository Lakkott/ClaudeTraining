#!/usr/bin/env bash
set -e

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

# Create venv if missing
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate venv
source venv/Scripts/activate 2>/dev/null || source venv/bin/activate

# Install / sync dependencies
pip install -q -r requirements.txt

# Load .env
if [ -f ".env" ]; then
    set -a
    source .env
    set +a
else
    echo "Warning: .env file not found. Copy .env.example to .env and set ANTHROPIC_API_KEY."
fi

# Run the agent
python src/dashboard.py
