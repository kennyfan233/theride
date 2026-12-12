#!/bin/sh
set -eu
cd "$(dirname "$0")"
ride_python=.venv/bin/python
ride_diagrid=diagrid
if [ ! -x "$ride_python" ] && [ -x ../../work/venv/bin/python ]; then ride_python=../../work/venv/bin/python; fi
if ! command -v diagrid >/dev/null 2>&1 && [ -x ../../work/diagrid-cli/node_modules/.bin/diagrid ]; then ride_diagrid=../../work/diagrid-cli/node_modules/.bin/diagrid; fi
if [ ! -f .env ]; then echo 'Configure .env using README.md first.'; exit 1; fi
printf 'The Ride — http://127.0.0.1:8001\nAfter a crash, run this launcher again.\n'
ENGINE=diagrid MEMORY_PROVIDER=neo4j MODEL_PROVIDER=preview ENABLE_DEMO_CONTROLS=1 "$ride_diagrid" dev run --project the-ride --id the-ride --approve --skip-managed-pubsub --skip-managed-kv -- "$ride_python" -m uvicorn app.main:app --host 127.0.0.1 --port 8001
