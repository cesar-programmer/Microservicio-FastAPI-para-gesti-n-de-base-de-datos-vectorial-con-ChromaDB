# src/vector-service/backends/chroma_backend.py
from functools import lru_cache
import os
from typing import List, Dict, Optional, Any

# LangChain
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

# Chroma nativo solo para listar/borrar colecciones
import chromadb

from .base import BaseVectorStore


class LCChromaBackend(BaseVectorStore):
    def __init__(self, persist_dir: str, openai_key: Optional[str] = None,
                 openai_model: str = "text-embedding-3-small"):
        self.persist_dir = persist_dir
        self.openai_key = openai_key
        self.openai_model = openai_model
        os.makedirs(self.persist_dir, exist_ok=True)

    @lru_cache(maxsize=64)
    def _vs(self, name: str) -> Chroma:
        emb = OpenAIEmbeddings(model=self.openai_model, api_key=self.openai_key) if self.openai_key else None
        return Chroma(
            collection_name=name,
            persist_directory=self.persist_dir,
            embedding_function=emb,  # <- asegura embeddings consistentes
        )

    # -------- API ----------
    def list_collections(self) -> List[str]:
        client = chromadb.PersistentClient(path=self.persist_dir)
        return [c.name for c in client.list_collections()]

    def get_or_create(self, name: str) -> None:
        _ = self._vs(name)

    def delete_collection(self, name: str) -> None:
        client = chromadb.PersistentClient(path=self.persist_dir)
        client.delete_collection(name)

    def count(self, name: str) -> int:
        return self._vs(name)._collection.count()  # type: ignore[attr-defined]

    def upsert(
        self,
        name: str,
        ids: List[str],
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        vs = self._vs(name)
        vs.add_texts(texts=documents, metadatas=metadatas, ids=ids)
        # ¡OJO! No llames vs.persist(): en langchain_chroma >= 0.1 no existe y no se necesita.
        # Persistencia es automática con persist_directory.

    def query(
        self,
        name: str,
        query_text: str,
        k: int = 4,
        where: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        vs = self._vs(name)
        # En LangChain el filtro se pasa como "filter"
        docs_scores = vs.similarity_search_with_score(query_text, k=k, filter=where)
        hits = []
        for doc, score in docs_scores:
            hits.append({
                "id": doc.metadata.get("id") or doc.metadata.get("source") or "",
                "distance": float(score),
                "document": doc.page_content,
                "metadata": dict(doc.metadata),
            })
        return {"hits": hits}

    def delete(
        self,
        name: str,
        where: Optional[Dict[str, Any]] = None,
        ids: Optional[List[str]] = None,
    ) -> None:
        self._vs(name)._collection.delete(where=where, ids=ids)  # type: ignore[attr-defined]
