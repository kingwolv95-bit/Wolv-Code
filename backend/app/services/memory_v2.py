import time
import json
import os
from typing import Any, Dict, List, Optional
import sqlite3


class MemoryV2:
    """Advanced memory backing store using SQLite for long-term and semantic memories."""

    def __init__(self, db_path: str):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init()

    def _init(self):
        c = self.conn.cursor()
        c.execute(
            """CREATE TABLE IF NOT EXISTS memories (id TEXT PRIMARY KEY, kind TEXT, ts REAL, data TEXT)"""
        )
        c.execute("""CREATE INDEX IF NOT EXISTS idx_mem_kind ON memories(kind)""")
        self.conn.commit()

    def add_memory(self, id: str, kind: str, data: Dict[str, Any]):
        c = self.conn.cursor()
        c.execute(
            "REPLACE INTO memories (id, kind, ts, data) VALUES (?,?,?,?)",
            (id, kind, time.time(), json.dumps(data)),
        )
        self.conn.commit()

    def get_memory(self, id: str) -> Optional[Dict[str, Any]]:
        c = self.conn.cursor()
        c.execute("SELECT data FROM memories WHERE id=?", (id,))
        r = c.fetchone()
        if not r:
            return None
        try:
            return json.loads(r[0])
        except Exception:
            return {"raw": r[0]}

    def query_memories(
        self, kind: Optional[str] = None, q: Optional[str] = None, limit: int = 20
    ) -> List[Dict[str, Any]]:
        c = self.conn.cursor()
        if kind and q:
            like = f"%{q.lower()}%"
            c.execute(
                "SELECT id, kind, ts, data FROM memories WHERE kind=? AND lower(data) LIKE ? ORDER BY ts DESC LIMIT ?",
                (kind, like, limit),
            )
        elif kind:
            c.execute(
                "SELECT id, kind, ts, data FROM memories WHERE kind=? ORDER BY ts DESC LIMIT ?",
                (kind, limit),
            )
        elif q:
            like = f"%{q.lower()}%"
            c.execute(
                "SELECT id, kind, ts, data FROM memories WHERE lower(data) LIKE ? ORDER BY ts DESC LIMIT ?",
                (like, limit),
            )
        else:
            c.execute(
                "SELECT id, kind, ts, data FROM memories ORDER BY ts DESC LIMIT ?",
                (limit,),
            )
        out = []
        for id, kind, ts, data in c.fetchall():
            try:
                d = json.loads(data)
            except Exception:
                d = {"raw": data}
            out.append({"id": id, "kind": kind, "ts": ts, "data": d})
        return out

    def delete_memory(self, id: str):
        c = self.conn.cursor()
        c.execute("DELETE FROM memories WHERE id=?", (id,))
        self.conn.commit()
