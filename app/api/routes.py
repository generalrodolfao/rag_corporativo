from __future__ import annotations

import re
from fastapi import APIRouter, HTTPException
from pathlib import Path

from app.config import settings
from app.models.schemas import (
    IngestRequest,
    IngestResponse,
    QueryRequest,
    QueryResponse,
    HealthResponse,
    SourceInfo,
)
from app.ingestion import loader, db as structured_db
from app.ingestion.extractor import extract as extract_structured
from app.vector_store import chroma_client
from app.retrieval import retriever
from app.generation import llm as llm_module
from app.generation import text_to_sql
from app.api.router import classify as classify_question

router = APIRouter()

DOC_TYPE_KEYWORDS = {
    "nota_fiscal": ["nota fiscal", "notas fiscais", "nf-e", "nfe"],
    "orcamento": ["orçamento", "orcamento", "orçamentos", "orcamentos", "proposta comercial"],
    "boleto": ["boleto", "boletos", "titulo de cobranca", "cobrança"],
}


def _detect_doc_type_filter(q: str) -> dict | None:
    ql = q.lower()
    for doctype, kws in DOC_TYPE_KEYWORDS.items():
        if any(kw in ql for kw in kws):
            return {"doc_type": doctype}
    return None


def _detect_source_filter(q: str) -> dict | None:
    ql = q.lower().strip()
    patterns = [
        (r'\bnota[_\s]+fiscal[_\s](\d{3})\b', 'nota_fiscal'),
        (r'\b(?:orcamento|orçamento)[_\s](\d{3})\b', 'orcamento'),
        (r'\bboleto[_\s](\d{3})\b', 'boleto'),
    ]
    for pat, prefix in patterns:
        m = re.search(pat, ql)
        if m:
            return {"source": f"{prefix}_{m.group(1)}"}
    return None


def _answer_meta(q: str, sources: list[SourceInfo], total: int) -> str:
    ql = q.lower()
    cat_counts: dict[str, int] = {}
    tipo_map = {
        "nota": "Notas Fiscais",
        "orcamento": "Orçamentos",
        "orçamento": "Orçamentos",
        "boleto": "Boletos",
    }
    for s in sources:
        name = s.name.lower()
        label = "Outros"
        for kw, lb in tipo_map.items():
            if kw in name:
                label = lb
                break
        cat_counts[label] = cat_counts.get(label, 0) + s.chunks

    if re.search(r"quantas?\s+notas?\s+fiscais?", ql):
        return f"Temos **{cat_counts.get('Notas Fiscais', 0)}** notas fiscais indexadas."
    if re.search(r"quantos?\s+(orcamento|orçamento)", ql):
        return f"Temos **{cat_counts.get('Orçamentos', 0)}** orçamentos indexados."
    if re.search(r"quantos?\s+boletos?", ql):
        return f"Temos **{cat_counts.get('Boletos', 0)}** boletos indexados."
    if re.search(r"(categorias?|tipos?)", ql):
        lines = [f"  - **{k}**: {v} documentos" for k, v in sorted(cat_counts.items())]
        return f"Temos **{total}** documentos no total, distribuídos em:\n" + "\n".join(lines)

    cat_lines = [f"  - **{k}**: {v}" for k, v in sorted(cat_counts.items())]
    return f"Temos **{total}** documentos indexados.\n" + "\n".join(cat_lines)


@router.get("/health", response_model=HealthResponse)
async def health():
    ollama_ok = llm_module.check_ollama()
    total = chroma_client.count_documents()
    sources = chroma_client.list_sources()

    return HealthResponse(
        status="ok" if ollama_ok else "degraded",
        ollama_connected=ollama_ok,
        chroma_collection=settings.chroma_collection,
        total_documents=total,
        sources=[SourceInfo(**s) for s in sources],
    )


@router.get("/debug")
async def debug():
    import os
    return {
        "llm_provider": settings.llm_provider,
        "llm_model": settings.llm_model,
        "llm_provider_env": os.environ.get("LLM_PROVIDER", "NOT_SET"),
        "openrouter_key": "SET" if os.environ.get("OPENROUTER_API_KEY") else "NOT_SET",
    }


@router.post("/ingest", response_model=list[IngestResponse])
async def ingest(req: IngestRequest):
    results: list[IngestResponse] = []
    file_paths = req.file_paths

    if not file_paths:
        data_dir = Path(settings.data_dir)
        if data_dir.is_dir():
            file_paths = [
                str(p) for p in data_dir.rglob("*")
                if p.suffix.lower() in {".pdf", ".docx", ".html", ".htm", ".csv", ".txt"}
            ]
        else:
            raise HTTPException(status_code=400, detail="No file paths and data dir not found")

    async for result in loader.ingest_files(file_paths, req.source_type, req.source_name):
        if result["status"] == "error":
            results.append(IngestResponse(
                source=result["source"],
                chunks=0,
                status=f"error: {result.get('detail', 'unknown')}",
            ))
        elif result["status"] == "loaded":
            ids = chroma_client.add_documents(result["documents"])

            for doc in result["documents"]:
                fp = doc.metadata.get("file_path", "")
                src = doc.metadata.get("source", "")
                dt = doc.metadata.get("doc_type", "")
                if fp and src and dt in ("nota_fiscal", "boleto", "orcamento"):
                    try:
                        data = extract_structured(fp, src, dt)
                        if dt == "nota_fiscal":
                            structured_db.insert_nota_fiscal(data, fp)
                        elif dt == "boleto":
                            structured_db.insert_boleto(data, fp)
                        elif dt == "orcamento":
                            structured_db.insert_orcamento(data, fp)
                    except Exception as e:
                        print(f"[extract] Error extracting {src}: {e}")

            results.append(IngestResponse(
                source=result["source"],
                chunks=result["chunks"],
                status=f"indexed ({len(ids)} chunks)",
            ))

    return results


@router.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest):
    sources_data = chroma_client.list_sources()
    total_count = chroma_client.count_documents()
    q = req.question

    route = classify_question(q)

    if route == "meta":
        sources_info = [SourceInfo(**s) for s in sources_data]
        answer = _answer_meta(q, sources_info, total_count)
        return QueryResponse(question=q, answer=answer, sources=[])

    if route == "sql":
        sql_answer = text_to_sql.answer_from_sql(q)
        if sql_answer:
            return QueryResponse(question=q, answer=sql_answer, sources=[])

    doc_type_filter = _detect_doc_type_filter(q)
    source_filter = _detect_source_filter(q)
    effective_filter = req.filter or source_filter or doc_type_filter

    docs, sql_results = retriever.retrieve(
        q, k=req.k, include_sql=req.include_sql, filter=effective_filter,
    )

    if not docs and not sql_results:
        return QueryResponse(
            question=q,
            answer="Não encontrei informações relevantes nos documentos e bases indexadas.",
            sources=[],
        )

    context = retriever.format_context(docs, sql_results)
    source_summary = f"\n### Metadados da base\nTotal de documentos na base: {total_count}\n"
    for s in sources_data:
        source_summary += f"- {s['name']}: {s['chunks']} chunk(s)\n"
    context = source_summary + "\n" + context

    answer = llm_module.generate_answer(q, context)

    return QueryResponse(question=q, answer=answer, sources=docs, sql_results=sql_results)


@router.get("/sources", response_model=list[SourceInfo])
async def list_sources():
    return [SourceInfo(**s) for s in chroma_client.list_sources()]


@router.delete("/sources")
async def clear_all():
    chroma_client.delete_collection()
    structured_db.clear_all()
    return {"status": "database cleared"}



