import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.ingestion.loader import load_file
from app.vector_store.chroma_client import add_documents, count_documents, list_sources

DATA = Path(__file__).resolve().parent.parent / "data"

CATEGORIES = {
    "notas_fiscais": "Nota Fiscal",
    "orcamentos": "Orcamento",
    "boletos": "Boleto",
}

total = 0
for folder, label in CATEGORIES.items():
    dirpath = DATA / folder
    if not dirpath.is_dir():
        print(f"[skip] {dirpath} not found")
        continue
    pdfs = sorted(dirpath.glob("*.pdf"))
    print(f"\n--- {label} ({len(pdfs)} arquivos) ---")
    for pdf in pdfs:
        docs = load_file(str(pdf), source_name=f"{label}_{pdf.stem}")
        ids = add_documents(docs)
        total += len(ids)
        print(f"  {pdf.name} -> {len(ids)} chunks indexados")

print(f"\nTotal: {total} chunks | Total no Chroma: {count_documents()}")
print(f"Fontes: {list_sources()}")
