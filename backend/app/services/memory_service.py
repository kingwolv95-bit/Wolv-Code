import uuid
import time
from typing import Optional, List, Dict, Any
from .memory_v2 import MemoryV2


class MemoryService:
    """High-level memory service reusing MemoryV2 for kinds:
    - conversation
    - project
    - knowledge
    - execution
    """

    def __init__(self, db_path: str):
        self.store = MemoryV2(db_path)

    def add(
        self, kind: str, data: Dict[str, Any], id: Optional[str] = None
    ) -> Dict[str, Any]:
        _id = id or str(uuid.uuid4())
        rec = {"id": _id, "kind": kind, "ts": time.time(), "data": data}
        self.store.add_memory(_id, kind, rec)
        return rec

    def get(self, id: str) -> Optional[Dict[str, Any]]:
        return self.store.get_memory(id)

    def query(
        self, kind: Optional[str] = None, q: Optional[str] = None, limit: int = 20
    ) -> List[Dict[str, Any]]:
        return self.store.query_memories(kind=kind, q=q, limit=limit)

    def delete(self, id: str):
        self.store.delete_memory(id)

    def summarize(self, kind: Optional[str] = None, limit: int = 20) -> Dict[str, Any]:
        # simple summary: counts and latest items
        items = self.query(kind=kind, limit=limit)
        count = len(items)
        latest = items[0] if items else None
        return {"kind": kind, "count": count, "latest": latest}
