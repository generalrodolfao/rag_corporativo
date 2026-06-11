from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

from app.config import settings
from app.ingestion.extractor import NotaFiscal, Boleto, Orcamento

DB_PATH = Path(settings.chroma_persist_dir).parent / "structured.db"


def get_conn() -> sqlite3.Connection:
    return sqlite3.connect(str(DB_PATH))


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS documentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT UNIQUE NOT NULL,
            tipo TEXT NOT NULL,
            file_path TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS notas_fiscais (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            documento_id INTEGER NOT NULL REFERENCES documentos(id),
            numero TEXT,
            serie TEXT,
            emitente_razao TEXT,
            emitente_cnpj TEXT,
            emitente_endereco TEXT,
            destinatario_nome TEXT,
            destinatario_cnpj TEXT,
            data_emissao TEXT,
            chave_acesso TEXT,
            protocolo TEXT,
            valor_total REAL
        );

        CREATE TABLE IF NOT EXISTS nota_fiscal_itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nota_fiscal_id INTEGER NOT NULL REFERENCES notas_fiscais(id),
            codigo TEXT,
            descricao TEXT,
            quantidade INTEGER,
            valor_unitario REAL,
            valor_total REAL
        );

        CREATE TABLE IF NOT EXISTS boletos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            documento_id INTEGER NOT NULL REFERENCES documentos(id),
            numero_documento TEXT,
            nosso_numero TEXT,
            beneficiario TEXT,
            beneficiario_cnpj TEXT,
            pagador_nome TEXT,
            pagador_cpf TEXT,
            data_vencimento TEXT,
            data_emissao TEXT,
            valor REAL,
            multa_percentual REAL,
            juros_percentual REAL,
            desconto REAL
        );

        CREATE TABLE IF NOT EXISTS orcamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            documento_id INTEGER NOT NULL REFERENCES documentos(id),
            numero TEXT,
            cliente TEXT,
            vendedor TEXT,
            data_emissao TEXT,
            validade_dias INTEGER,
            subtotal REAL,
            desconto_percentual REAL,
            desconto_valor REAL,
            total_geral REAL,
            condicoes_pagamento TEXT,
            forma_pagamento TEXT,
            prazo_entrega TEXT
        );

        CREATE TABLE IF NOT EXISTS orcamento_itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            orcamento_id INTEGER NOT NULL REFERENCES orcamentos(id),
            item INTEGER,
            descricao TEXT,
            quantidade INTEGER,
            valor_unitario REAL,
            valor_total REAL
        );
    """)
    conn.commit()
    conn.close()


def insert_nota_fiscal(data: NotaFiscal, file_path: str):
    conn = get_conn()
    conn.execute(
        "INSERT OR IGNORE INTO documentos (source, tipo, file_path) VALUES (?, ?, ?)",
        (data.source, "nota_fiscal", file_path),
    )
    row = conn.execute("SELECT id FROM documentos WHERE source = ?", (data.source,)).fetchone()
    doc_id = row[0]

    conn.execute(
        """INSERT OR REPLACE INTO notas_fiscais
        (documento_id, numero, serie, emitente_razao, emitente_cnpj, emitente_endereco,
         destinatario_nome, destinatario_cnpj, data_emissao, chave_acesso, protocolo, valor_total)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (doc_id, data.numero, data.serie, data.emitente_razao, data.emitente_cnpj,
         data.emitente_endereco, data.destinatario_nome, data.destinatario_cnpj,
         data.data_emissao, data.chave_acesso, data.protocolo, data.valor_total),
    )
    nf_id = conn.execute(
        "SELECT id FROM notas_fiscais WHERE documento_id = ?", (doc_id,)
    ).fetchone()[0]

    conn.execute("DELETE FROM nota_fiscal_itens WHERE nota_fiscal_id = ?", (nf_id,))
    for item in data.itens:
        conn.execute(
            """INSERT INTO nota_fiscal_itens
            (nota_fiscal_id, codigo, descricao, quantidade, valor_unitario, valor_total)
            VALUES (?,?,?,?,?,?)""",
            (nf_id, item["codigo"], item["descricao"], item["quantidade"],
             item["valor_unitario"], item["valor_total"]),
        )
    conn.commit()
    conn.close()


def insert_boleto(data: Boleto, file_path: str):
    conn = get_conn()
    conn.execute(
        "INSERT OR IGNORE INTO documentos (source, tipo, file_path) VALUES (?, ?, ?)",
        (data.source, "boleto", file_path),
    )
    row = conn.execute("SELECT id FROM documentos WHERE source = ?", (data.source,)).fetchone()
    doc_id = row[0]

    conn.execute(
        """INSERT OR REPLACE INTO boletos
        (documento_id, numero_documento, nosso_numero, beneficiario, beneficiario_cnpj,
         pagador_nome, pagador_cpf, data_vencimento, data_emissao, valor,
         multa_percentual, juros_percentual, desconto)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (doc_id, data.numero_documento, data.nosso_numero, data.beneficiario,
         data.beneficiario_cnpj, data.pagador_nome, data.pagador_cpf,
         data.data_vencimento, data.data_emissao, data.valor,
         data.multa_percentual, data.juros_percentual, data.desconto),
    )
    conn.commit()
    conn.close()


def insert_orcamento(data: Orcamento, file_path: str):
    conn = get_conn()
    conn.execute(
        "INSERT OR IGNORE INTO documentos (source, tipo, file_path) VALUES (?, ?, ?)",
        (data.source, "orcamento", file_path),
    )
    row = conn.execute("SELECT id FROM documentos WHERE source = ?", (data.source,)).fetchone()
    doc_id = row[0]

    conn.execute(
        """INSERT OR REPLACE INTO orcamentos
        (documento_id, numero, cliente, vendedor, data_emissao, validade_dias,
         subtotal, desconto_percentual, desconto_valor, total_geral,
         condicoes_pagamento, forma_pagamento, prazo_entrega)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (doc_id, data.numero, data.cliente, data.vendedor, data.data_emissao,
         data.validade_dias, data.subtotal, data.desconto_percentual,
         data.desconto_valor, data.total_geral, data.condicoes_pagamento,
         data.forma_pagamento, data.prazo_entrega),
    )
    orc_id = conn.execute(
        "SELECT id FROM orcamentos WHERE documento_id = ?", (doc_id,)
    ).fetchone()[0]

    conn.execute("DELETE FROM orcamento_itens WHERE orcamento_id = ?", (orc_id,))
    for item in data.itens:
        conn.execute(
            """INSERT INTO orcamento_itens
            (orcamento_id, item, descricao, quantidade, valor_unitario, valor_total)
            VALUES (?,?,?,?,?,?)""",
            (orc_id, item["item"], item["descricao"], item["quantidade"],
             item["valor_unitario"], item["valor_total"]),
        )
    conn.commit()
    conn.close()


def execute_sql(query: str) -> list[dict]:
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cursor = conn.execute(query)
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def list_tables() -> list[str]:
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    tables = [r["name"] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()]
    conn.close()
    return tables


def table_schemas() -> str:
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    lines = []
    for table in list_tables():
        cols = conn.execute(f"PRAGMA table_info({table})").fetchall()
        col_str = ", ".join(f"{c['name']} ({c['type']})" for c in cols)
        lines.append(f"  {table}({col_str})")
    conn.close()
    return "\n".join(lines)


def clear_all():
    if DB_PATH.exists():
        DB_PATH.unlink()
