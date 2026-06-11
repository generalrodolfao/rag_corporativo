from __future__ import annotations

from typing import Optional

from langchain_core.documents import Document

from app.config import settings
from app.vector_store import chroma_client
from app.ingestion.sql_connector import execute_query, list_tables, describe_table
from app.models.schemas import DocumentChunk


def _doc_to_chunk(doc: Document, score: float = 0.0) -> DocumentChunk:
    return DocumentChunk(
        content=doc.page_content,
        source=doc.metadata.get("source", "unknown"),
        page=doc.metadata.get("page"),
        score=score,
    )


def retrieve_documents(query: str, k: int | None = None, filter: Optional[dict] = None) -> list[DocumentChunk]:
    if filter:
        results = chroma_client.search_with_filter(query, filter, k=k or settings.k_retrieval)
    else:
        results = chroma_client.similarity_search(query, k=k or settings.k_retrieval)

    chunks: list[DocumentChunk] = []
    for doc, score in results:
        chunks.append(_doc_to_chunk(doc, score))
    return chunks


def retrieve_sql(query: str) -> Optional[list[dict]]:
    prompt = query.lower()
    try:
        tables = list_tables()
        if not tables:
            return None

        table_context = []
        for t in tables:
            cols = describe_table(t)
            col_names = ", ".join(c["name"] for c in cols)
            table_context.append(f"{t}: ({col_names})")

        sql_prompt = f"""Given the question and table schemas, generate a SQL query.

Tables:
{chr(10).join(table_context)}

Question: {query}

Return ONLY the SQL query, no explanations."""

        from app.generation.llm import get_llm
        llm = get_llm()
        sql_query = llm.invoke(sql_prompt).strip()
        sql_query = sql_query.replace("```sql", "").replace("```", "").strip()

        results = execute_query(sql_query)
        return results
    except Exception as e:
        print(f"[sql] Error: {e}")
        return None


def retrieve(
    question: str,
    k: int | None = None,
    include_sql: bool = False,
    filter: Optional[dict] = None,
) -> tuple[list[DocumentChunk], Optional[list[dict]]]:
    docs = retrieve_documents(question, k=k, filter=filter)
    sql_results = None
    if include_sql:
        sql_results = retrieve_sql(question)
    return docs, sql_results


def format_context(docs: list[DocumentChunk], sql_results: Optional[list[dict]] = None) -> str:
    parts = ["### Documentos relevantes\n"]
    for i, d in enumerate(docs, 1):
        header = f"[{i}] Fonte: {d.source}"
        if d.page is not None:
            header += f" (página {d.page})"
        header += f" (relevância: {d.score:.3f})"
        parts.append(f"{header}\n{d.content}\n")

    if sql_results:
        parts.append("### Dados do banco SQL\n")
        for row in sql_results:
            parts.append(f"{row}\n")

    return "\n".join(parts)
