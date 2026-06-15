import json
import os
import re
import uuid
from datetime import datetime
from typing import Any, Dict, List

from .exporter import Exporter


class ArtifactService:
    def __init__(self, data_dir: str, store=None):
        self.data_dir = data_dir
        self.workspaces_dir = os.path.join(data_dir, "workspaces")
        self.artifacts_dir = os.path.join(data_dir, "artifacts")
        self.manifest_path = os.path.join(self.artifacts_dir, "artifacts.json")
        self.exporter = Exporter(data_dir)
        self.store = store
        os.makedirs(self.artifacts_dir, exist_ok=True)

    def _safe_name(self, name: str) -> str:
        return re.sub(r"[^A-Za-z0-9._-]", "_", name or "artifact")

    def _load_manifest(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.manifest_path):
            return []
        try:
            with open(self.manifest_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return list(data) if isinstance(data, list) else []
        except Exception:
            return []

    def _save_manifest(self, items: List[Dict[str, Any]]) -> None:
        with open(self.manifest_path, "w", encoding="utf-8") as f:
            json.dump(items, f, indent=2)

    def generate(self, workspace_id: str, kind: str = "export") -> Dict[str, Any]:
        ws_path = os.path.join(self.workspaces_dir, workspace_id)
        if not os.path.exists(ws_path):
            raise FileNotFoundError("workspace not found")

        meta_path = os.path.join(ws_path, "workspace.json")
        if not os.path.exists(meta_path):
            raise FileNotFoundError("workspace metadata not found")

        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

        if meta.get("validation_status") != "approved":
            raise PermissionError("workspace not approved for export")

        name = meta.get("name") or workspace_id
        artifact_id = str(uuid.uuid4())
        archive_name = f"{self._safe_name(name)}_{workspace_id}_{kind}_{artifact_id[:8]}.zip"
        archive_path = os.path.join(self.artifacts_dir, archive_name)

        result = self.exporter.export_workspace(ws_path, archive_path)
        archive_file = result.get("archive") or archive_path
        if not os.path.exists(archive_file):
            archive_file = archive_path

        item = {
            "artifact_id": artifact_id,
            "workspace_id": workspace_id,
            "kind": kind,
            "name": name,
            "archive_path": archive_file,
            "created_at": datetime.utcnow().isoformat() + "Z",
            "status": "ready",
            "size_bytes": os.path.getsize(archive_file) if os.path.exists(archive_file) else 0,
            "metadata": {"source": ws_path, "result": result},
        }

        items = self._load_manifest()
        items.append(item)
        self._save_manifest(items)

        if self.store is not None and hasattr(self.store, "set"):
            self.store.set(f"artifact:{artifact_id}", json.dumps(item))

        return item

    def list(self) -> List[Dict[str, Any]]:
        return self._load_manifest()
