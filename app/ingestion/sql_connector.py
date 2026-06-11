from __future__ import annotations

from typing import Optional

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from app.config import settings


_engine: Optional[Engine] = None


def get_engine() -> Optional[Engine]:
    global _engine
    if _engine is not None:
        return _engine
    conn_str = settings.sql_connection_string
    if not conn_str:
        return None
    _engine = create_engine(conn_str, pool_pre_ping=True)
    return _engine


def execute_query(query: str) -> list[dict]:
    engine = get_engine()
    if engine is None:
        raise RuntimeError("SQL connection string not configured")
    with engine.connect() as conn:
        result = conn.execute(text(query))
        columns = list(result.keys())
        rows = [dict(zip(columns, row)) for row in result.fetchall()]
    return rows


def list_tables() -> list[str]:
    engine = get_engine()
    if engine is None:
        return []
    inspector = __import__("sqlalchemy", fromlist=["inspect"]).inspect(engine)
    return inspector.get_table_names()


def describe_table(table_name: str) -> list[dict]:
    engine = get_engine()
    if engine is None:
        return []
    inspector = __import__("sqlalchemy", fromlist=["inspect"]).inspect(engine)
    columns = inspector.get_columns(table_name)
    return [{"name": c["name"], "type": str(c["type"])} for c in columns]
