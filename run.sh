#!/usr/bin/env bash
set -euo pipefail

VENV=".venv"

if [ ! -d "$VENV" ]; then
    echo "Criando virtual environment..."
    python3 -m venv "$VENV"
fi

source "$VENV/bin/activate"

if [ -f .env ]; then
    set -a
    source .env
    set +a
fi

if ! pip show -q fastapi 2>/dev/null; then
    echo "Instalando dependências..."
    pip install -q -r requirements.txt
fi

echo "Iniciando servidor RAG Corporativo (provider: ${LLM_PROVIDER:-ollama})..."
echo "Docs: http://localhost:8000/docs"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
