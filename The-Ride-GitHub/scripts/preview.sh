#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
if ! .venv/bin/python -c 'import fastapi, uvicorn, dotenv' 2>/dev/null; then
  .venv/bin/pip install -r requirements-preview.txt
fi
# Explicit rehearsal flags override any live .env configuration.
ENGINE=preview PROVIDERS=preview MEMORY_PROVIDER=preview MODEL_PROVIDER=preview ENABLE_DEMO_CONTROLS=1 \
  exec .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
