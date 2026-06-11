from __future__ import annotations

import csv
from pathlib import Path
from typing import AsyncGenerator

from langchain_community.document_loaders import (
    PyMuPDFLoader,
    Docx2txtLoader,
    UnstructuredHTMLLoader,
    CSVLoader,
    TextLoader,
)
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings


LOADER_MAP: dict[str, type] = {
    ".pdf": PyMuPDFLoader,
    ".docx": Docx2txtLoader,
    ".html": UnstructuredHTMLLoader,
    ".htm": UnstructuredHTMLLoader,
    ".csv": CSVLoader,
    ".txt": TextLoader,
}


def _detect_type(file_path: str, force_type: str | None = None) -> str:
    if force_type and force_type != "auto":
        return force_type
    ext = Path(file_path).suffix.lower()
    if ext in LOADER_MAP:
        return ext
    if ext == ".sql":
        return "sql"
    return ".txt"


def _get_loader(file_path: str, ext: str):
    loader_cls = LOADER_MAP.get(ext)
    if loader_cls is None:
        raise ValueError(f"No loader for extension: {ext}")
    return loader_cls(file_path)


def _split_documents(docs: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ".", " ", ""],
    )
    return splitter.split_documents(docs)


def _infer_doc_type(file_path: str) -> str:
    path = Path(file_path).resolve()
    parent_dir = path.parent.name.lower()
    if "nota" in parent_dir or "nf" in parent_dir:
        return "nota_fiscal"
    if "orc" in parent_dir or "orç" in parent_dir:
        return "orcamento"
    if "bolet" in parent_dir:
        return "boleto"
    return "outros"


def load_file(file_path: str, source_name: str | None = None) -> list[Document]:
    ext = _detect_type(file_path)
    if ext == "sql":
        raise ValueError("Use load_sql for .sql files")

    loader = _get_loader(file_path, ext)
    docs = loader.load()

    name = source_name or Path(file_path).stem
    doc_type = _infer_doc_type(file_path)
    for doc in docs:
        doc.metadata["source"] = name
        doc.metadata["type"] = ext.lstrip(".")
        doc.metadata["doc_type"] = doc_type
        doc.metadata["file_path"] = str(Path(file_path).resolve())

    return _split_documents(docs)


def load_directory(dir_path: str) -> list[Document]:
    all_docs: list[Document] = []
    supported = set(LOADER_MAP.keys())
    base = Path(dir_path)

    for fpath in base.rglob("*"):
        if fpath.suffix.lower() in supported:
            try:
                docs = load_file(str(fpath))
                all_docs.extend(docs)
            except Exception as e:
                print(f"[ingestion] Skipping {fpath}: {e}")

    return all_docs


async def ingest_files(
    file_paths: list[str], source_type: str = "auto", source_name: str | None = None
) -> AsyncGenerator[dict, None]:
    for fp in file_paths:
        path = Path(fp)
        if not path.exists():
            yield {"source": fp, "status": "error", "detail": "File not found", "chunks": 0}
            continue
        try:
            docs = load_file(fp, source_name or path.stem)
            yield {
                "source": fp,
                "status": "loaded",
                "chunks": len(docs),
                "documents": docs,
            }
        except Exception as exc:
            yield {"source": fp, "status": "error", "detail": str(exc), "chunks": 0}
