from __future__ import annotations

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.vectorstores import VectorStoreRetriever

from app.config import settings
from app.embeddings.provider import get_embeddings


_vector_store: Chroma | None = None


def _store() -> Chroma:
    global _vector_store
    if _vector_store is None:
        _vector_store = Chroma(
            collection_name=settings.chroma_collection,
            embedding_function=get_embeddings(),
            persist_directory=settings.chroma_persist_dir,
        )
    return _vector_store


def add_documents(docs: list[Document]) -> list[str]:
    return _store().add_documents(docs)


def get_retriever(k: int | None = None) -> VectorStoreRetriever:
    return _store().as_retriever(
        search_kwargs={"k": k or settings.k_retrieval}
    )


def similarity_search(query: str, k: int | None = None) -> list[Document]:
    return _store().similarity_search_with_relevance_scores(
        query, k=k or settings.k_retrieval
    )


def count_documents() -> int:
    return _store()._collection.count()


def list_sources() -> list[dict]:
    col = _store()._collection
    results = col.get(include=["metadatas"])
    seen: dict[str, dict] = {}
    for meta in (results.get("metadatas") or []):
        if meta:
            name = meta.get("source", "unknown")
            if name not in seen:
                seen[name] = {"name": name, "type": meta.get("type", "unknown"), "chunks": 0}
            seen[name]["chunks"] += 1
    return list(seen.values())


def delete_collection() -> None:
    _store().delete_collection()
    global _vector_store
    _vector_store = None


def search_with_filter(query: str, filter: dict, k: int | None = None) -> list[Document]:
    return _store().similarity_search_with_relevance_scores(
        query, k=k or settings.k_retrieval, filter=filter
    )
