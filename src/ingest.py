"""Read the PDFs in data/ and index them for search."""
import hashlib
from pathlib import Path

import chromadb
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
STORE = ROOT / ".chroma"


def chunk(text, size=800, overlap=150):
    """Split text into overlapping pieces."""
    return [text[i:i + size] for i in range(0, len(text), size - overlap)]


def build_index():
    """Return the search index, rebuilding it only when the PDFs change."""
    pdfs = sorted(DATA.glob("*.pdf"))
    stamp = "".join(f"{p.name}{p.stat().st_size}" for p in pdfs)
    name = "docs3_" + hashlib.md5(stamp.encode()).hexdigest()[:12]
    db = chromadb.PersistentClient(path=str(STORE))
    collection = db.get_or_create_collection(name)
    done = STORE / f"{name}.done"
    if not done.exists():
        for number, pdf in enumerate(pdfs, start=1):
            pages = PdfReader(pdf).pages
            print(f"File {number}/{len(pdfs)}: {pdf.name} "
                  f"({len(pages)} pages)", flush=True)
            ids, docs, metas = [], [], []
            for page_no, page in enumerate(pages, start=1):
                for n, piece in enumerate(chunk(page.extract_text() or "")):
                    ids.append(f"{pdf.name}-{page_no}-{n}")
                    docs.append(f"{pdf.stem.replace('_', ' ')}\n{piece}")
                    metas.append({"source": pdf.name, "page": page_no})
            for i in range(0, len(ids), 64):
                collection.upsert(ids=ids[i:i + 64], documents=docs[i:i + 64],
                                  metadatas=metas[i:i + 64])
                print(f"  {min(i + 64, len(ids))}/{len(ids)} pieces", flush=True)
        if collection.count() == 0:
            raise ValueError("Add text-based PDFs to the data folder.")
        done.touch()
    collection.query(query_texts=["warm up"], n_results=1)  # load model early
    return collection