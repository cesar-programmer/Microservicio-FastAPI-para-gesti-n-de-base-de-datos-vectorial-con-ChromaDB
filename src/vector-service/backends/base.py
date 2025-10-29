# Base backend interface
from typing import List, Dict, Optional, Any
from abc import ABC, abstractmethod

class BaseVectorStore(ABC):
    @abstractmethod
    def list_collections(self) -> List[str]: ...

    @abstractmethod
    def get_or_create(self, name: str) -> None: ...

    @abstractmethod
    def delete_collection(self, name: str) -> None: ...

    @abstractmethod
    def count(self, name: str) -> int: ...

    @abstractmethod
    def upsert(self, name: str, ids: List[str], documents: List[str], metadatas: Optional[List[Dict[str, Any]]] = None) -> None: ...

    @abstractmethod
    def query(self, name: str, query_text: str, k: int = 4, where: Optional[Dict[str, Any]] = None) -> Dict[str, Any]: ...

    @abstractmethod
    def delete(self, name: str, where: Optional[Dict[str, Any]] = None, ids: Optional[List[str]] = None) -> None: ...