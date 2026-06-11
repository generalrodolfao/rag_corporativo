from __future__ import annotations

import re

SQL_PATTERNS = [
    r"total\s+(de|dos|das|geral)",
    r"soma\s+(de|dos|das)",
    r"somados?",
    r"valor\s+total",
    r"(mais\s+caro|mais\s+barato|maior|menor)",
    r"maiores?\s+|menores?",
    r"mais\s+(caro|barato|vendido|caros|baratos|vendidos)",
    r"menos\s+(caro|barato|vendido)",
    r"ranking|rank|top\s+\d+",
    r"(maior|menor)\s+(valor|preço|preco|total)",
    r"quanto\s+custa",
    r"valores?\s+",
    r"media|média|medio|médio",
    r"media\s+(de|dos|das)",
    r"itens?\s+(mais|menos)",
    r"produtos?\s+(mais|menos)",
    r"servicos?\s+(mais|menos)",
    r"quantidade\s+(total|de)",
    r"agrupa[dr]",
    r"ordenad[oa]",
    r"lista\s+(de|dos|das|todos)",
    r"listar\s+(todos|os|as)",
    r"qual\s+o\s+(maior|menor|mais)",
    r"quais\s+(os|as|são)",
    r"destes?\s+",
    r"entre\s+[\d.,]+\s+e\s+[\d.,]+",
    r"acima\s+de",
    r"abaixo\s+de",
    r"superior",
    r"inferior",
]

META_PATTERNS = [
    r"quantos?\s+(documentos|arquivos|pdfs|itens)",
    r"quantas?\s+(notas?\s+fiscais?|notas?|faturas?)",
    r"quantos?\s+(orcamentos?|orçamentos?)",
    r"quantos?\s+(boletos?)",
    r"listar?\s+(todos?\s+os)?\s*(documentos|arquivos|fontes)",
    r"mostrar?\s+(todos?\s+os)?\s*(documentos|arquivos|fontes)",
    r"tem\s+(quantos|quantas)",
    r"total\s+de\s+(documentos|arquivos)",
    r"categorias?\s*(dispon[ií]veis)?",
    r"tipos?\s*de\s*(documentos)?",
    r"(quais|quais\s+são)\s+(os|as)\s*(tipos|categorias|fontes)",
]


def classify(question: str) -> str:
    ql = question.lower().strip()
    if any(re.search(p, ql) for p in META_PATTERNS):
        return "meta"
    if any(re.search(p, ql) for p in SQL_PATTERNS):
        return "sql"
    return "rag"
