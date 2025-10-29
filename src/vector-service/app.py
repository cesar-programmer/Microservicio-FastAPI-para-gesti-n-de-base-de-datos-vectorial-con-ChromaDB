# Vector Service Application
# src/app.py
import os
import tempfile
from typing import Dict, Any, Optional, List

from fastapi import FastAPI, UploadFile, File, HTTPException, Header, Depends
from pydantic import BaseModel
from dotenv import load_dotenv

from backends.chroma_backend import LCChromaBackend
from utils.loaders import (
    load_txt_inline,
    load_text_file,
    load_pdf,
    load_docx,
    load_pptx,
    load_url,
)

load_dotenv()
app = FastAPI(title="Vector Service", version="0.1.0")

# --- Auth opcional ---
API_TOKEN = os.getenv("API_BEARER_TOKEN")


def auth(authorization: Optional[str] = Header(None)):
    if not API_TOKEN:
        return True
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing bearer token")
    if authorization.split(" ", 1)[1] != API_TOKEN:
        raise HTTPException(403, "Invalid token")
    return True


# --- Backend ---
backend = LCChromaBackend(
    persist_dir=os.getenv("CHROMA_PERSIST_DIR", "./chroma_db"),
    openai_key=os.getenv("OPENAI_API_KEY"),
    openai_model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
)
DEFAULT_COLLECTION = os.getenv("DEFAULT_COLLECTION", "docs")


# --- Models ---
class UpsertText(BaseModel):
    text: str
    metadata: Optional[Dict[str, Any]] = None
    collection: Optional[str] = DEFAULT_COLLECTION
    doc_id: Optional[str] = None


class QueryBody(BaseModel):
    query: str
    top_k: int = 4
    filters: Optional[Dict[str, Any]] = None
    collection: Optional[str] = DEFAULT_COLLECTION


class DeleteBody(BaseModel):
    ids: List[str]
    collection: Optional[str] = DEFAULT_COLLECTION


# --- Endpoints ---
@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/collections", dependencies=[Depends(auth)])
def list_collections():
    return {"collections": backend.list_collections()}


@app.post("/collections", dependencies=[Depends(auth)])
def create_collection(name: str):
    backend.get_or_create(name)
    return {"ok": True, "name": name}


@app.delete("/collections/{name}", dependencies=[Depends(auth)])
def delete_collection(name: str):
    backend.delete_collection(name)
    return {"ok": True}


@app.get("/collections/{name}/stats", dependencies=[Depends(auth)])
def stats(name: str):
    return {"name": name, "count": backend.count(name)}


@app.post("/upsert/text", dependencies=[Depends(auth)])
def upsert_text(body: UpsertText):
    """
    Usa loader inline (que ya hace split) para generar Document[],
    luego mapeamos a listas de textos + metadatos + ids.
    """
    docs = load_txt_inline(body.text)
    if not docs:
        raise HTTPException(400, "Empty text")

    parts = [d.page_content for d in docs]
    base = (body.doc_id or "doc")
    ids = [f"{base}_{i}" for i in range(len(parts))]

    metas: List[Dict[str, Any]] = []
    for i, d in enumerate(docs):
        m = dict(body.metadata or {})
        # conserva metadata producida por el loader y añade chunk_index
        m = {**d.metadata, **m}
        m.setdefault("source", m.get("source", "inline"))
        m["chunk_index"] = i
        metas.append(m)

    backend.upsert(body.collection, ids, parts, metas)
    return {"ok": True, "chunks": len(parts)}


@app.post("/upsert/file", dependencies=[Depends(auth)])
async def upsert_file(collection: str, file: UploadFile = File(...)):
    """
    Guarda temporalmente, elige loader según el sufijo,
    convierte Document[] a textos/metadatos/ids y upsert.
    """
    suffix = os.path.splitext(file.filename)[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        # Selección de loader por extensión
        if suffix == ".pdf":
            docs = load_pdf(tmp_path)
        elif suffix == ".docx":
            docs = load_docx(tmp_path)
        elif suffix == ".pptx":
            docs = load_pptx(tmp_path)
        else:
            # default: .txt / .md (u otros de texto plano)
            docs = load_text_file(tmp_path)

        if not docs:
          size = os.path.getsize(tmp_path)
          raise HTTPException(
              400,
          detail=f"No text extracted (file={file.filename}, size={size} bytes). "
              f"Si es PDF escaneado, activa OCR o convierte a texto.",
        )

        if not docs:
            raise HTTPException(400, "No text extracted")

        parts = [d.page_content for d in docs]
        ids = [f"{os.path.basename(file.filename)}_{i}" for i in range(len(parts))]
        metas: List[Dict[str, Any]] = []
        for i, d in enumerate(docs):
            m = {**d.metadata, "source": file.filename, "chunk_index": i}
            metas.append(m)

        backend.upsert(collection, ids, parts, metas)
        return {"ok": True, "chunks": len(parts)}
    finally:
        os.unlink(tmp_path)


@app.post("/upsert/url", dependencies=[Depends(auth)])
def upsert_url(url: str, collection: str = DEFAULT_COLLECTION):
    """
    Usa loader de URL (HTML->texto), ya hace split vía utils.chunking.
    """
    docs = load_url(url)
    if not docs:
        raise HTTPException(400, "No text extracted")

    parts = [d.page_content for d in docs]
    ids = [f"{os.path.basename(url)}_{i}" for i in range(len(parts))]
    metas: List[Dict[str, Any]] = []
    for i, d in enumerate(docs):
        m = {**d.metadata, "source": url, "chunk_index": i}
        metas.append(m)

    backend.upsert(collection, ids, parts, metas)
    return {"ok": True, "chunks": len(parts)}


@app.post("/query", dependencies=[Depends(auth)])
def query(body: QueryBody):
    res = backend.query(
        body.collection, body.query, k=body.top_k, where=body.filters
    )
    items = [
        {
            "id": h["id"],
            "text": h["document"],
            "metadata": h["metadata"],
            "score": h["distance"],
        }
        for h in res["hits"]
    ]
    return {"items": items}


@app.post("/delete", dependencies=[Depends(auth)])
def delete(body: DeleteBody):
    backend.delete(body.collection, ids=body.ids)
    return {"ok": True, "deleted": len(body.ids)}
