import time
import json
from typing import Dict, Any, List


class PatchLedger:
    def __init__(self, store):
        self.store = store

    def _key(self, patch_id: str) -> str:
        return f"patch:{patch_id}"

    def record(self, patch_id: str, record: Dict[str, Any]):
        k = self._key(patch_id)
        rec = dict(record)
        rec["ts"] = time.time()
        self.store.set(k, json.dumps(rec))

    def get(self, patch_id: str) -> Dict[str, Any]:
        k = self._key(patch_id)
        raw = self.store.get(k)
        if not raw:
            return {}
        try:
            return json.loads(raw)
        except Exception:
            return {}

    def is_applied(self, patch_id: str) -> bool:
        rec = self.get(patch_id)
        return bool(rec.get("applied"))

    def list_for_run(self, run_id: str) -> List[Dict[str, Any]]:
        keys = [k for k in self.store.list_keys() if k.startswith("patch:")]
        out = []
        for k in keys:
            try:
                v = json.loads(self.store.get(k))
                if v.get("run_id") == run_id:
                    out.append(v)
            except Exception:
                continue
        return out

    def list_for_snapshot(
        self, workspace_id: str, snapshot_name: str
    ) -> List[Dict[str, Any]]:
        keys = [k for k in self.store.list_keys() if k.startswith("patch:")]
        out = []
        for k in keys:
            try:
                v = json.loads(self.store.get(k))
                sm = v.get("snapshot") or v.get("snapshot_name")
                if v.get("workspace_id") == workspace_id and sm == snapshot_name:
                    out.append(v)
            except Exception:
                continue
        return out
