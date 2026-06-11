from __future__ import annotations

from app.ingestion import db

EXAMPLES = [
    ("qual o valor total das notas fiscais?",
     "SELECT SUM(valor_total) FROM notas_fiscais"),
    ("qual o orcamento mais caro?",
     "SELECT * FROM orcamentos ORDER BY total_geral DESC LIMIT 1"),
    ("qual o boleto de maior valor?",
     "SELECT * FROM boletos ORDER BY valor DESC LIMIT 1"),
    ("qual a media de valor dos boletos?",
     "SELECT AVG(valor) FROM boletos"),
    ("quantas notas fiscais tem valor acima de 20000?",
     "SELECT COUNT(*) FROM notas_fiscais WHERE valor_total > 20000"),
    ("quais itens do orcamento mais caro?",
     "SELECT oi.* FROM orcamento_itens oi JOIN orcamentos o ON oi.orcamento_id = o.id ORDER BY o.total_geral DESC LIMIT 10"),
]


def generate_sql(question: str) -> str | None:
    from app.generation.llm import get_llm

    schemas = db.table_schemas()
    examples_str = "\n".join(f"Q: {q}\nSQL: {s}" for q, s in EXAMPLES)

    prompt = f"""You are a SQLite expert. Given the tables and a question, generate a SQL query.

Tables:
{schemas}

Examples:
{examples_str}

Rules:
- Return ONLY the SQL query, no markdown, no explanation, no backticks.
- Use SUM/AVG/COUNT for aggregations.
- Always use the correct column names from the table definition above.
- Order amounts are in REAL columns (valor_total, total_geral, valor, subtotal, etc.).
- Date columns are TEXT in DD/MM/AAAA format.

Question: {question}
SQL:"""

    llm = get_llm()
    try:
        resp = llm.invoke(prompt)
        sql = resp.content.strip()
        sql = sql.replace("```sql", "").replace("```", "").strip()
        if not sql.upper().startswith(("SELECT", "WITH")):
            print(f"[text-to-sql] Invalid SQL: {sql[:100]}")
            return None
        return sql
    except Exception as e:
        print(f"[text-to-sql] LLM error: {e}")
        return None


def answer_from_sql(question: str) -> str | None:
    sql = generate_sql(question)
    if not sql:
        return None
    try:
        rows = db.execute_sql(sql)
    except Exception as e:
        print(f"[text-to-sql] Exec error: {e}")
        return None

    if not rows:
        return None

    from app.generation.llm import get_llm

    rows_str = "\n".join(str(r) for r in rows[:20])
    prompt = f"""You are a data analyst assistant. Given the query result, answer the user's question in Portuguese.

SQL result:
{rows_str}

Question: {question}

Write a short, direct answer using the data. Format currency values in R$ with Brazilian formatting (e.g., R$ 1.500,00). Do not add any explanation or reasoning."""
    try:
        llm = get_llm()
        resp = llm.invoke(prompt)
        answer = resp.content.strip()
        return answer
    except Exception as e:
        vals = "; ".join(str(list(r.values())[0]) for r in rows[:3]) if rows else ""
        return f"Resultado: {vals}" if vals else None
