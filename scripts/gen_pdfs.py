from fpdf import FPDF
from pathlib import Path
from datetime import datetime, timedelta
import random

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class PDFGen(FPDF):
    def header(self):
        pass

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 7)
        self.cell(0, 8, f"Pagina {self.page_no()}/{{nb}}", align="C")


def gen_nota_fiscal(i: int):
    pdf = PDFGen()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(0, 5, "NOTA FISCAL - DOCUMENTO FISCAL ELETRONICO - NF-e", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, f"NOTA FISCAL N. {1000 + i}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)

    emit = datetime(2026, 1, 1) + timedelta(days=random.randint(0, 150))
    vals = {
        "Numero": f"NF-{1000 + i}",
        "Serie": f"{random.choice(['A', 'B', 'C'])}-{random.randint(1, 5)}",
        "Data de Emissao": emit.strftime("%d/%m/%Y"),
        "Hora": f"{random.randint(8, 18)}:{random.randint(0, 59):02d}",
        "Valor Total": f"R$ {random.uniform(1500, 45000):,.2f}",
        "Base de Calculo ICMS": f"R$ {random.uniform(1000, 40000):,.2f}",
        "Valor ICMS": f"R$ {random.uniform(100, 8000):,.2f}",
        "CFOP": f"{random.choice(['5101', '5102', '5401', '6101'])}",
        "Natureza da Operacao": random.choice([
            "Venda de mercadoria", "Prestacao de servico",
            "Venda para consumidor final", "Remessa"
        ]),
    }

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "EMITENTE", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, "Razao Social: Empresa Modelo Ltda.", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"CNPJ: {random.randint(10,99)}.{random.randint(100,999)}.{random.randint(100,999)}/0001-{random.randint(10,99)}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, "Endereco: Av. Paulista, 1000 - Sao Paulo, SP", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "DESTINATARIO", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, f"Cliente: {random.choice(['Distribuicao ABC Ltda', 'Comercio XYZ S.A.', 'Servicos Delta Ltda', 'Industria Omega SA', 'Tech Solutions Brasil'])}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"CNPJ/CPF: {random.randint(10,99)}.{random.randint(100,999)}.{random.randint(100,999)}/0001-{random.randint(10,99)}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "DADOS DA NOTA", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    for k, v in vals.items():
        pdf.cell(0, 6, f"{k}: {v}", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "ITENS", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)

    headers = ["Cod", "Descricao", "Qtd", "Valor Unit", "Total"]
    col_w = [20, 80, 15, 35, 30]
    for h, w in zip(headers, col_w):
        pdf.cell(w, 7, h, border=1)
    pdf.ln()

    for j in range(random.randint(2, 5)):
        qtd = random.randint(1, 50)
        vu = random.uniform(20, 2000)
        row = [
            f"{random.randint(100,999)}",
            random.choice(["Produto A", "Servico de Consultoria", "Software Corporativo", "Suporte Tecnico Premium", "Licenca Anual"]),
            str(qtd),
            f"R$ {vu:,.2f}",
            f"R$ {qtd * vu:,.2f}"
        ]
        for v, w in zip(row, col_w):
            pdf.cell(w, 6, v, border=1)
        pdf.ln()

    pdf.ln(3)
    pdf.set_font("Helvetica", "I", 8)
    pdf.cell(0, 5, "Chave de Acesso: {}{}{}{}{}{}{}{}{}{}{}{}{}".format(
        *[str(random.randint(0,9)) for _ in range(13)]
    ), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, f"Protocolo de Autorizacao: {random.randint(100000000,999999999)}", new_x="LMARGIN", new_y="NEXT")

    pdf.output(str(DATA_DIR / "notas_fiscais" / f"nota_fiscal_{i:03d}.pdf"))


def gen_orcamento(i: int):
    pdf = PDFGen()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(0, 5, "ORCAMENTO - PROPOSTA COMERCIAL - COTACAO DE PRECOS", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, f"ORCAMENTO N. {2000 + i}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)

    emissao = datetime(2026, 2, 1) + timedelta(days=random.randint(0, 120))
    val = random.uniform(5000, 120000)
    clientes = ["Tech Solutions Brasil", "Distribuidora Nacional Ltda", "Grupo Empresarial XYZ",
                 "Consultoria Estrategica SA", "Hospital Sao Lucas", "Prefeitura Municipal de Exemplo",
                 "Construtora Alpha Ltda", "Transportadora Beta Logistica"]

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "EMPRESA", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, "Empresa Modelo Ltda.", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, "Fone: (11) 3000-1234 | Email: contato@empresa.com", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "CLIENTE", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    cliente = random.choice(clientes)
    pdf.cell(0, 6, f"Cliente: {cliente}", new_x="LMARGIN", new_y="NEXT")

    vendedor = random.choice(["Carlos Silva", "Ana Oliveira", "Roberto Santos", "Juliana Costa", "Fernando Almeida"])
    pdf.cell(0, 6, f"Vendedor: {vendedor}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Data de Emissao: {emissao.strftime('%d/%m/%Y')}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Validade da Proposta: {random.randint(15, 60)} dias", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "ITENS DO ORCAMENTO", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)

    headers = ["Item", "Descricao", "Qtd", "Valor Unit.", "Total"]
    col_w = [15, 85, 15, 35, 30]
    for h, w in zip(headers, col_w):
        pdf.cell(w, 7, h, border=1)
    pdf.ln()

    itens = [
        ("Consultoria em TI", 200),
        ("Desenvolvimento Web", 350),
        ("Suporte Mensal", 150),
        ("Hospedagem Cloud", 100),
        ("Treinamento Corporativo", 180),
        ("Licenca de Software", 500),
        ("Migracao de Dados", 280),
        ("Auditoria de Seguranca", 220),
    ]
    subtotal = 0
    for j, (desc, vu) in enumerate(random.sample(itens, random.randint(3, 6)), 1):
        qtd = random.randint(1, 12)
        total_item = qtd * vu
        subtotal += total_item
        row = [str(j), desc, str(qtd), f"R$ {vu:,.2f}", f"R$ {total_item:,.2f}"]
        for v, w in zip(row, col_w):
            pdf.cell(w, 6, v, border=1)
        pdf.ln()

    pdf.ln(3)
    desc_pct = random.uniform(0, 15)
    desconto = subtotal * desc_pct / 100
    total_final = subtotal - desconto

    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, f"Subtotal: R$ {subtotal:,.2f}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Desconto ({desc_pct:.0f}%): -R$ {desconto:,.2f}", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, f"Total Geral: R$ {total_final:,.2f}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.set_font("Helvetica", "", 8)
    pdf.cell(0, 5, f"Condicoes de Pagamento: {random.randint(1, 6)}x de R$ {total_final / random.randint(1, 6):,.2f}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, f"Forma de Pagamento: {random.choice(['Boleto Bancario', 'Transferencia bancaria', 'PIX', 'Cartao de Credito'])}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, f"Prazo de entrega: {random.randint(15, 90)} dias apos aprovacao", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    pdf.set_font("Helvetica", "I", 8)
    pdf.cell(0, 5, "Observacao: Proposta valida por 30 dias. Precos sujeitos a reajuste.", new_x="LMARGIN", new_y="NEXT")

    pdf.output(str(DATA_DIR / "orcamentos" / f"orcamento_{i:03d}.pdf"))


def gen_boleto(i: int):
    pdf = PDFGen()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(0, 5, "BOLETO BANCARIO - TITULO DE COBRANCA - DOCUMENTO DE PAGAMENTO", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "BOLETO BANCARIO", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    venc = datetime(2026, 3, 1) + timedelta(days=random.randint(1, 60))
    val = random.uniform(100, 15000)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "DADOS DO BENEFICIARIO", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, "Empresa Modelo Ltda.", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, "CNPJ: 12.345.678/0001-90", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "DADOS DO PAGADOR", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, f"Pagador: {random.choice(['Joao da Silva', 'Maria Oliveira', 'Carlos Pereira', 'Ana Santos', 'Pedro Costa', 'Distribuidora Nacional SA', 'Comercio ABC Ltda'])}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"CPF/CNPJ: {random.randint(10,99)}.{random.randint(100,999)}.{random.randint(100,999)}-{random.randint(10,99)}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "INFORMACOES DO BOLETO", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, f"Nosso Numero: {random.randint(100000, 999999)}-{random.randint(0,9)}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Numero do Documento: {random.randint(1000000, 9999999)}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Data de Vencimento: {venc.strftime('%d/%m/%Y')}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Data de Emissao: {(venc - timedelta(days=random.randint(5, 30))).strftime('%d/%m/%Y')}", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, f"Valor do Documento: R$ {val:,.2f}", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(5)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 6, f"Multa por atraso: 2.00%", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Juros por atraso: 0.33% ao dia", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Desconto ate vencimento: R$ {val * 0.05:,.2f}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.set_font("Courier", "", 10)
    cod_barras = "".join(str(random.randint(0, 9)) for _ in range(48))
    pdf.cell(0, 8, f"{cod_barras[:12]} {cod_barras[12:24]} {cod_barras[24:36]} {cod_barras[36:48]}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "I", 7)
    pdf.cell(0, 4, "Linha digitavel (representacao do codigo de barras)", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    pdf.set_font("Helvetica", "", 8)
    pdf.cell(0, 5, "Apos o vencimento, cobrar multa de 2% e juros de 0,33% ao dia.", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, "Pagavel em qualquer agencia bancaria ate a data de vencimento.", new_x="LMARGIN", new_y="NEXT")

    pdf.output(str(DATA_DIR / "boletos" / f"boleto_{i:03d}.pdf"))


if __name__ == "__main__":
    print("Gerando 10 Notas Fiscais...")
    for i in range(10):
        gen_nota_fiscal(i)
    print("Gerando 10 Orcamentos...")
    for i in range(10):
        gen_orcamento(i)
    print("Gerando 10 Boletos...")
    for i in range(10):
        gen_boleto(i)
    print(f"Total: 30 PDFs gerados em {DATA_DIR}/")
