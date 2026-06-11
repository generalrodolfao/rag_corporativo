from __future__ import annotations

import os
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class Settings:
    app_name: str = "RAG Corporativo"
    app_version: str = "0.1.0"
    debug: bool = os.getenv("DEBUG", "true").lower() == "true"

    llm_provider: str = os.getenv("LLM_PROVIDER", "ollama")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
    llm_model: str = os.getenv("LLM_MODEL", "phi")
    llm_temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    llm_max_tokens: int = int(os.getenv("LLM_MAX_TOKENS", "2048"))

    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
    openrouter_model: str = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "1000"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    k_retrieval: int = int(os.getenv("K_RETRIEVAL", "4"))

    chroma_persist_dir: str = os.getenv(
        "CHROMA_PERSIST_DIR",
        str(Path(__file__).resolve().parent.parent / "chroma_db"),
    )
    chroma_collection: str = os.getenv("CHROMA_COLLECTION", "documentos_corporativos")

    data_dir: str = os.getenv(
        "DATA_DIR",
        str(Path(__file__).resolve().parent.parent / "data"),
    )

    sql_connection_string: str = os.getenv("SQL_CONNECTION_STRING", "")

    sources: list[str] = field(default_factory=lambda: ["pdf", "docx", "html", "csv"])


settings = Settings()
