import json
from typing import Dict, Any, List


class VersionManager:
    """Simple mapping of workflow runs to workspace snapshots stored in sqlite_store."""

    def __init__(self, store):
        self.store = store

    def _key(self, run_id: str) -> str:
        return f"version:{run_id}"

    def record(
        self,
        run_id: str,
        workspace_id: str,
        snapshot_name: str,
        patch_id: str = None,
        metadata: Dict[str, Any] = None,
    ):
        rec = {
            "run_id": run_id,
            "workspace_id": workspace_id,
            "snapshot": snapshot_name,
            "patch_id": patch_id,
            "metadata": metadata or {},
        }
        self.store.set(self._key(run_id), json.dumps(rec))
        # index by workspace
        wkey = f"workspace_versions:{workspace_id}"
        raw = self.store.get(wkey)
        arr = []
        if raw:
            try:
                arr = json.loads(raw)
            except Exception:
                arr = []
        if run_id not in arr:
            arr.append(run_id)
            self.store.set(wkey, json.dumps(arr))
        return rec

    def get(self, run_id: str) -> Dict[str, Any]:
        raw = self.store.get(self._key(run_id))
        if not raw:
            return {}
        try:
            return json.loads(raw)
        except Exception:
            return {}

    def list_for_workspace(self, workspace_id: str) -> List[Dict[str, Any]]:
        wkey = f"workspace_versions:{workspace_id}"
        raw = self.store.get(wkey)
        out = []
        if not raw:
            return out
        try:
            ids = json.loads(raw)
        except Exception:
            return out
        for rid in ids:
            r = self.get(rid)
            if r:
                out.append(r)
        return out
