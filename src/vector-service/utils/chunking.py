# src/utils/chunking.py
import os
from typing import List
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except Exception:
    RecursiveCharacterTextSplitter = None  # fallback

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))

def split_text(text: str) -> List[str]:
    text = (text or "").strip()
    if not text:
        return []
    if RecursiveCharacterTextSplitter:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP, add_start_index=True
        )
        return [c for c in splitter.split_text(text) if c.strip()]
    # fallback: lineal
    out, i, n = [], 0, len(text)
    step = max(CHUNK_SIZE - CHUNK_OVERLAP, 1)
    while i < n:
        out.append(text[i:i+CHUNK_SIZE])
        i += step
    return out
