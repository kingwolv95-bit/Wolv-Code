from typing import Dict, Any
from ..storage.sqlite_store import SQLiteStore


class MemoryManager:
    def __init__(self, store: SQLiteStore):
        self.store = store

    def log_run(self, run_id: str, record: Dict[str, Any]):
        # store as simple JSON string
        import json

        self.store.set(f"run:{run_id}", json.dumps(record))
