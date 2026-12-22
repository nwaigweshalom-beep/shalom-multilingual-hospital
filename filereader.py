# filereader.py - ONLY read PDF, no langchain wahala
from pathlib import Path
from typing import List
from pypdf import PdfReader
from langchain_core.documents import Document

def load_hospital_pdf() -> List[Document]:
    pdf_path = Path(__file__).parent / "shalom_hospital.pdf"
    if not pdf_path.exists():
        print(f"PDF not found: {pdf_path}")
        return []
    reader = PdfReader(str(pdf_path))
    docs = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        docs.append(Document(page_content=text, metadata={"page": i, "source": pdf_path.name}))
    print(f"Loaded {len(docs)} pages from {pdf_path.name}")
    return docs

if __name__ == "__main__":
    docs = load_hospital_pdf()
    print(docs[0].page_content[:500] if docs else "No docs")