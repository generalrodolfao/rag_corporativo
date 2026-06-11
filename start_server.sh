#!/usr/bin/env bash
cd "$(dirname "$0")"
source .venv/bin/activate
if [ -f .env ]; then
    set -o allexport
    source .env
    set +o allexport
fi
nohup python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > /tmp/rag.log 2>&1 &
echo "Server PID: $!"
