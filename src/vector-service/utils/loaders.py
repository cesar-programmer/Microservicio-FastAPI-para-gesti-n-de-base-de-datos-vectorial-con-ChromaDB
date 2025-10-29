# src/utils/loaders.py
from typing import List
from pathlib import Path
from langchain_core.documents import Document
from .chunking import split_text  # usa tu splitter del microservicio
import re

# --- helper ---
def _to_docs(text: str, source: str) -> List[Document]:
    chunks = split_text((text or "").strip())
    return [Document(page_content=c, metadata={"source": source}) for c in chunks if c.strip()]

# --- inline ---
def load_txt_inline(text: str) -> List[Document]:
    return _to_docs(text, "inline") if text and text.strip() else []

# --- archivos texto ---
def load_text_file(path: str) -> List[Document]:
    p = Path(path)
    if not p.exists() or p.suffix.lower() not in {".txt", ".md"}:
        return []
    raw = p.read_text(encoding="utf-8", errors="ignore")
    return _to_docs(raw, str(p))

def load_folder(folder: str) -> List[Document]:
    p = Path(folder)
    files = sorted([*p.glob("**/*.txt"), *p.glob("**/*.md")])
    docs: List[Document] = []
    for f in files:
        docs += load_text_file(str(f))
    return docs

# --- PDF ---
def load_pdf(path: str) -> List[Document]:
    from pypdf import PdfReader
    p = Path(path)
    if not p.exists() or p.suffix.lower() != ".pdf":
        return []
    reader = PdfReader(str(p))
    raw = "\n\n".join(page.extract_text() or "" for page in reader.pages)
    return _to_docs(raw, str(p))

# --- DOCX ---
def load_docx(path: str) -> List[Document]:
    from docx import Document as Docx
    p = Path(path)
    if not p.exists() or p.suffix.lower() != ".docx":
        return []
    d = Docx(str(p))
    raw = "\n".join(par.text for par in d.paragraphs)
    return _to_docs(raw, str(p))

# --- PPTX ---
def load_pptx(path: str) -> List[Document]:
    from pptx import Presentation
    p = Path(path)
    if not p.exists() or p.suffix.lower() != ".pptx":
        return []
    prs = Presentation(str(p))
    texts = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text:
                texts.append(shape.text)
    raw = "\n".join(texts)
    return _to_docs(raw, str(p))

# --- URL (HTML→texto) ---
def load_url(url: str) -> List[Document]:
    import requests
    from bs4 import BeautifulSoup
    if not re.match(r"^https?://", url or ""):
        return []
    html = requests.get(url, timeout=20).text
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style"]):
        t.decompose()
    text = soup.get_text("\n")
    return _to_docs(text, url)
