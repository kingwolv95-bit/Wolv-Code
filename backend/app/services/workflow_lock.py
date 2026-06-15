import time
import json
from typing import Optional


class WorkflowLockManager:
    def __init__(self, store):
        self.store = store

    def _key(self, run_id: str) -> str:
        return f"wf_lock:{run_id}"

    def acquire(self, run_id: str, owner: str, ttl: int = 60) -> bool:
        k = self._key(run_id)
        now = time.time()
        raw = self.store.get(k)
        if raw:
            try:
                rec = json.loads(raw)
                if rec.get("expires_at", 0) > now:
                    return False
            except Exception:
                pass
        payload = {"owner": owner, "acquired_at": now, "expires_at": now + ttl}
        self.store.set(k, json.dumps(payload))
        return True

    def release(self, run_id: str, owner: Optional[str] = None):
        k = self._key(run_id)
        raw = self.store.get(k)
        if not raw:
            return
        try:
            rec = json.loads(raw)
            if owner and rec.get("owner") != owner:
                return
        except Exception:
            pass
        self.store.set(k, "")

    def is_locked(self, run_id: str) -> bool:
        k = self._key(run_id)
        raw = self.store.get(k)
        if not raw:
            return False
        try:
            rec = json.loads(raw)
            return rec.get("expires_at", 0) > time.time()
        except Exception:
            return False
