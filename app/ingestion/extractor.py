from __future__ import annotations

import re
from dataclasses import dataclass

import fitz


@dataclass
class NotaFiscal:
    source: str
    numero: str
    serie: str
    emitente_razao: str
    emitente_cnpj: str
    emitente_endereco: str
    destinatario_nome: str
    destinatario_cnpj: str
    data_emissao: str
    valor_total: float
    chave_acesso: str
    protocolo: str
    itens: list[dict]


@dataclass
class Boleto:
    source: str
    numero_documento: str
    nosso_numero: str
    beneficiario: str
    beneficiario_cnpj: str
    pagador_nome: str
    pagador_cpf: str
    data_vencimento: str
    data_emissao: str
    valor: float
    multa_percentual: float
    juros_percentual: float
    desconto: float


@dataclass
class Orcamento:
    source: str
    numero: str
    cliente: str
    vendedor: str
    data_emissao: str
    validade_dias: int
    subtotal: float
    desconto_percentual: float
    desconto_valor: float
    total_geral: float
    condicoes_pagamento: str
    forma_pagamento: str
    prazo_entrega: str
    itens: list[dict]


def _parse_brl(v: str) -> float:
    return float(v.replace("R$", "").replace(",", "").strip())


def _rgx(pattern: str, text: str, group: int = 1, default: str = "") -> str:
    m = re.search(pattern, text)
    return m.group(group).strip() if m else default


def _parse_items_grouped(text: str, header_marker: str, skip_lines: int = 5) -> list[dict]:
    lines = text.split("\n")
    items = []
    i = 0
    while i < len(lines) and header_marker not in lines[i]:
        i += 1
    i += 1 + skip_lines
    while i + 4 < len(lines):
        cod = lines[i].strip()
        desc = lines[i + 1].strip()
        qtd = lines[i + 2].strip()
        vu = lines[i + 3].strip()
        vt = lines[i + 4].strip()
        if cod.isdigit() and qtd.isdigit():
            items.append({
                "codigo": cod,
                "descricao": desc,
                "quantidade": int(qtd),
                "valor_unitario": _parse_brl(vu),
                "valor_total": _parse_brl(vt),
            })
            i += 5
        else:
            break
    return items


def _parse_nf_items(text: str) -> list[dict]:
    return _parse_items_grouped(text, "ITENS", skip_lines=5)


def _parse_orcamento_items(text: str) -> list[dict]:
    lines = text.split("\n")
    items = []
    i = 0
    while i < len(lines) and "ITENS DO ORCAMENTO" not in lines[i]:
        i += 1
    i += 6
    while i + 4 < len(lines):
        item_num = lines[i].strip()
        desc = lines[i + 1].strip()
        qtd = lines[i + 2].strip()
        vu = lines[i + 3].strip()
        vt = lines[i + 4].strip()
        if item_num.isdigit() and qtd.isdigit():
            items.append({
                "item": int(item_num),
                "descricao": desc,
                "quantidade": int(qtd),
                "valor_unitario": _parse_brl(vu),
                "valor_total": _parse_brl(vt),
            })
            i += 5
        else:
            break
    return items


def extract_nota_fiscal(file_path: str, source: str) -> NotaFiscal:
    doc = fitz.open(file_path)
    text = doc[0].get_text()
    doc.close()

    itens = _parse_nf_items(text)

    return NotaFiscal(
        source=source,
        numero=_rgx(r"NOTA FISCAL N\.\s*(\S+)", text),
        serie=_rgx(r"Serie:\s*(\S+)", text),
        emitente_razao=_rgx(r"Razao Social:\s*(.+)", text),
        emitente_cnpj=_rgx(r"CNPJ:\s*([\d./-]+)", text),
        emitente_endereco=_rgx(r"Endereco:\s*(.+)", text),
        destinatario_nome=_rgx(r"Cliente:\s*(.+)", text),
        destinatario_cnpj=_rgx(r"CNPJ/CPF:\s*([\d./-]+)", text),
        data_emissao=_rgx(r"Data de Emissao:\s*(\S+)", text),
        valor_total=_parse_brl(_rgx(r"Valor Total:\s*(R\$\s*[\d.,]+)", text, default="R$ 0")),
        chave_acesso=_rgx(r"Chave de Acesso:\s*(\d+)", text),
        protocolo=_rgx(r"Protocolo de Autorizacao:\s*(\d+)", text),
        itens=itens,
    )


def extract_boleto(file_path: str, source: str) -> Boleto:
    doc = fitz.open(file_path)
    text = doc[0].get_text()
    doc.close()

    return Boleto(
        source=source,
        numero_documento=_rgx(r"Numero do Documento:\s*(\S+)", text),
        nosso_numero=_rgx(r"Nosso Numero:\s*(\S+)", text),
        beneficiario=_rgx(r"DADOS DO BENEFICIARIO\s*\n(.+)", text),
        beneficiario_cnpj=_rgx(r"CNPJ:\s*([\d./-]+)", text),
        pagador_nome=_rgx(r"Pagador:\s*(.+)", text),
        pagador_cpf=_rgx(r"CPF/CNPJ:\s*([\d./-]+)", text),
        data_vencimento=_rgx(r"Data de Vencimento:\s*(\S+)", text),
        data_emissao=_rgx(r"Data de Emissao:\s*(\S+)", text),
        valor=_parse_brl(_rgx(r"Valor do Documento:\s*(R\$\s*[\d.,]+)", text, default="R$ 0")),
        multa_percentual=float(_rgx(r"Multa por atraso:\s*([\d.,]+)%", text, default="0").replace(",", ".")),
        juros_percentual=float(_rgx(r"Juros por atraso:\s*([\d.,]+)%", text, default="0").replace(",", ".")),
        desconto=_parse_brl(_rgx(r"Desconto ate vencimento:\s*(R\$\s*[\d.,]+)", text, default="R$ 0")),
    )


def extract_orcamento(file_path: str, source: str) -> Orcamento:
    doc = fitz.open(file_path)
    text = doc[0].get_text()
    doc.close()

    itens = _parse_orcamento_items(text)

    return Orcamento(
        source=source,
        numero=_rgx(r"ORCAMENTO N\.\s*(\d+)", text),
        cliente=_rgx(r"Cliente:\s*(.+)", text),
        vendedor=_rgx(r"Vendedor:\s*(.+)", text),
        data_emissao=_rgx(r"Data de Emissao:\s*(\S+)", text),
        validade_dias=int(_rgx(r"Validade da Proposta:\s*(\d+)", text, default="0")),
        subtotal=_parse_brl(_rgx(r"Subtotal:\s*(R\$\s*[\d.,]+)", text, default="R$ 0")),
        desconto_percentual=float(_rgx(r"Desconto\s*\(([\d.,]+)%\)", text, default="0").replace(",", ".")),
        desconto_valor=_parse_brl(_rgx(r"Desconto.*:\s*-?\s*(R\$\s*[\d.,]+)", text, default="R$ 0")),
        total_geral=_parse_brl(_rgx(r"Total Geral:\s*(R\$\s*[\d.,]+)", text, default="R$ 0")),
        condicoes_pagamento=_rgx(r"Condicoes de Pagamento:\s*(.+)", text),
        forma_pagamento=_rgx(r"Forma de Pagamento:\s*(.+)", text),
        prazo_entrega=_rgx(r"Prazo de entrega:\s*(.+)", text),
        itens=itens,
    )


def extract(file_path: str, source: str, doc_type: str):
    if doc_type == "nota_fiscal":
        return extract_nota_fiscal(file_path, source)
    elif doc_type == "boleto":
        return extract_boleto(file_path, source)
    elif doc_type == "orcamento":
        return extract_orcamento(file_path, source)
    raise ValueError(f"Unknown doc_type: {doc_type}")
