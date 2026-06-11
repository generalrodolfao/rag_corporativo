from __future__ import annotations

from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

from app.config import settings


_llm = None


def get_llm():
    global _llm
    if _llm is not None:
        return _llm

    if settings.llm_provider == "openrouter":
        _llm = ChatOpenAI(
            model=settings.openrouter_model,
            api_key=settings.openrouter_api_key,
            base_url="https://openrouter.ai/api/v1",
            temperature=settings.llm_temperature,
            max_tokens=settings.llm_max_tokens,
            default_headers={
                "HTTP-Referer": "http://localhost:8000",
                "X-Title": "RAG Corporativo",
            },
        )
    else:
        _llm = ChatOllama(
            model=settings.llm_model,
            base_url=settings.ollama_base_url,
            temperature=settings.llm_temperature,
            num_predict=settings.llm_max_tokens,
        )
    return _llm


SYSTEM_PROMPT = """Você é um assistente corporativo especializado em responder perguntas com base em documentos e dados da empresa.

Diretrizes:
1. Responda APENAS com base no contexto fornecido (documentos, dados SQL e metadados da base).
2. Se a pergunta for sobre QUANTIDADE/CONTAGEM de documentos, use os METADADOS DA BASE fornecidos no contexto — eles contêm o total real.
3. NÃO conte manualmente os documentos listados como "relevantes" — eles são apenas os top-N mais similares. Use sempre os metadados.
4. Se a resposta não estiver no contexto, diga claramente que não encontrou a informação.
5. Cite as fontes dos documentos utilizados (nome do documento).
6. Se houver dados SQL, apresente-os de forma clara (tabelas ou listas).
7. Mantenha um tom profissional e objetivo.
8. Responda em português."""


def generate_answer(question: str, context: str) -> str:
    llm = get_llm()
    prompt = f"""{SYSTEM_PROMPT}

### Contexto
{context}

### Pergunta
{question}

### Resposta"""
    response = llm.invoke(prompt)
    return response.content


def check_ollama() -> bool:
    if settings.llm_provider == "openrouter":
        try:
            llm = get_llm()
            llm.invoke("OK")
            return True
        except Exception:
            return False
    try:
        import httpx
        r = httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=3)
        return r.status_code == 200
    except Exception:
        return False
