# src/utils/text_extract.py
from typing import List
from pathlib import Path
import re, requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
from docx import Document as Docx
from pptx import Presentation

def from_url(url: str) -> List[str]:
    if not re.match(r"^https?://", url or ""):
        return []
    html = requests.get(url, timeout=20).text
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style"]): t.decompose()
    return [soup.get_text("\n")]

def from_file(path: str) -> List[str]:
    p = Path(path)
    suf = p.suffix.lower()
    if suf in {".txt", ".md"}:
        return [p.read_text(encoding="utf-8", errors="ignore")]
    if suf == ".pdf":
        reader = PdfReader(str(p))
        return [(page.extract_text() or "") for page in reader.pages]
    if suf == ".docx":
        d = Docx(str(p))
        return ["\n".join(par.text for par in d.paragraphs)]
    if suf == ".pptx":
        prs = Presentation(str(p))
        slides = []
        for s in prs.slides:
            txt = []
            for shape in s.shapes:
                if hasattr(shape, "text") and shape.text:
                    txt.append(shape.text)
            slides.append("\n".join(txt))
        return slides
    return []
