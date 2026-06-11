from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Optional


class IngestRequest(BaseModel):
    file_paths: list[str] = Field(default_factory=list)
    source_type: str = Field(default="auto", description="pdf, docx, html, csv, sql, or auto")
    source_name: Optional[str] = Field(default=None, description="Identifier for this source")


class IngestResponse(BaseModel):
    source: str
    chunks: int
    status: str


class QueryRequest(BaseModel):
    question: str
    k: int = Field(default=4, ge=1, le=20)
    include_sql: bool = Field(default=False, description="Also query SQL databases")
    filter: Optional[dict] = None


class DocumentChunk(BaseModel):
    content: str
    source: str
    page: Optional[int] = None
    score: float = 0.0


class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: list[DocumentChunk] = Field(default_factory=list)
    sql_results: Optional[list[dict]] = None


class SourceInfo(BaseModel):
    name: str
    type: str
    chunks: int
    metadata: dict = Field(default_factory=dict)


class HealthResponse(BaseModel):
    status: str
    ollama_connected: bool
    chroma_collection: str
    total_documents: int
    sources: list[SourceInfo]
