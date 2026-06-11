# RAG Corporativo

Sistema de **RAG (Retrieval-Augmented Generation)** para documentos corporativos — notas fiscais, boletos e orçamentos — com roteador inteligente que decide entre **Metadados**, **Text-to-SQL** e **RAG clássico** conforme a pergunta.

## Stack

- **Python 3.14** + **FastAPI**
- **LangChain** (Ollama / OpenRouter)
- **ChromaDB** (embeddings + busca vetorial)
- **SQLite** (dados estruturados extraídos dos PDFs)
- **nomic-embed-text** (embeddings locais, via Ollama)

## Arquitetura

```
Pergunta
  │
  ▼
Router
  ├─ "quantos documentos?"    → Metadados (contagem exata)
  ├─ "valor total das NF?"    → Text-to-SQL → SQLite → resposta precisa
  └─ "quais servicos?"        → RAG (ChromaDB + LLM)
```

### Fluxo

1. PDFs são **extraídos** para dados estruturados em SQLite (6 tabelas: documentos, notas_fiscais, nota_fiscal_itens, boletos, orcamentos, orcamento_itens)
2. PDFs também são **chunkados e indexados** no ChromaDB para busca semântica
3. O **Router** classifica a pergunta em: `meta` / `sql` / `rag`
4. Cada rota usa o motor apropriado e retorna a resposta

## Pré-requisitos

- Python 3.14+
- [Ollama](https://ollama.com) com modelos:
  - `nomic-embed-text` (embeddings)
  - `phi` ou `llama3` (LLM local — opcional se usar OpenRouter)

## Setup

```bash
git clone git@github.com:generalrodolfao/rag_corporativo.git
cd rag_corporativo

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edite .env com suas chaves de API

# Gere PDFs de teste
python scripts/gen_pdfs.py

# Inicie o servidor
bash start_server.sh
```

Acesse `http://localhost:8000`

## Uso

### API

```bash
# Health check
curl localhost:8000/health

# Ingestão manual (opcional — dados de teste já vão indexados)
curl -X POST localhost:8000/ingest -H 'Content-Type: application/json' -d '{}'

# Queries
curl -X POST localhost:8000/query \
  -H 'Content-Type: application/json' \
  -d '{"question":"qual o valor total das notas fiscais?"}'

curl -X POST localhost:8000/query \
  -H 'Content-Type: application/json' \
  -d '{"question":"qual orcamento mais caro?"}'

curl -X POST localhost:8000/query \
  -H 'Content-Type: application/json' \
  -d '{"question":"quais servicos sao oferecidos?"}'
```

### Web UI

Abra `http://localhost:8000` no navegador — chat com upload de documentos e painel lateral.

## Exemplos

| Pergunta | Engine | Resposta |
|----------|--------|----------|
| "quantos boletos?" | Meta | 10 |
| "valor total das NF?" | SQL | R$ 255.287,45 |
| "orçamento mais caro?" | SQL | R$ 12.598,22 (Grupo Empresarial XYZ) |
| "média dos boletos?" | SQL | R$ 7.837,75 |
| "qual NF mais cara?" | RAG | NF 1006, R$ 33.449,89 |
| "boleto 005?" | Source filter | R$ 5.475,63 |

## Providers

| Provider | Modelo | Custo | Latência |
|----------|--------|-------|----------|
| **Ollama** (local) | phi / llama3 | Grátis | 2-5s / 30-60s |
| **OpenRouter** | GPT-4o-mini / Llama 3.1 70B | ~R$ 0,005/query | 1-3s |
| **NVIDIA NIM** | Llama 3.1 70B | Grátis (rate limited) | 5-17s |

Configure no `.env`:

```env
LLM_PROVIDER=openrouter
OPENROUTER_MODEL=openai/gpt-4o-mini
```

## Estrutura

```
rag_corporativo/
├── app/
│   ├── api/          # Rotas FastAPI + Router
│   ├── generation/   # LLM + Text-to-SQL
│   ├── ingestion/    # Loaders + Extractors + SQLite DB
│   ├── models/       # Schemas Pydantic
│   ├── retrieval/    # Retrieval + formatação
│   ├── vector_store/ # ChromaDB
│   ├── static/       # Web UI (index.html, slides.html)
│   └── main.py       # Entrypoint
├── scripts/
│   ├── gen_pdfs.py   # Geração de PDFs de teste
│   └── ingest_all.py # Ingestão em lote
├── .env.example      # Template de configuração
├── start_server.sh   # Script de inicialização
└── requirements.txt
```
