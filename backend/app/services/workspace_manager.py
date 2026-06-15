import os
import shutil
import uuid
import json
from datetime import datetime
from typing import Dict, Any
import tempfile


class WorkspaceManager:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        self.workspaces_dir = os.path.join(data_dir, "workspaces")
        os.makedirs(self.workspaces_dir, exist_ok=True)

    def create_workspace(self, project_path: str) -> Dict[str, Any]:
        ws_id = str(uuid.uuid4())
        dest = os.path.join(self.workspaces_dir, ws_id)
        shutil.copytree(project_path, dest)
        metadata = {
            "workspace_id": ws_id,
            "project_path": project_path,
            "workspace_path": dest,
            # preserve a friendly project name derived from the input path
            "name": os.path.basename(os.path.normpath(project_path)),
            "creation_date": datetime.utcnow().isoformat() + "Z",
            "status": "created",
            "active_snapshot": None,
            "validation_status": "unknown",
            # mark origin when source path is under system tempdir to avoid
            # accidentally persisting ephemeral test-generated projects
            # detect whether the source project path is under the system temp
            # directory; guard against cross-drive ValueError on Windows
        }
        try:
            is_temp = os.path.commonpath([project_path, tempfile.gettempdir()]) == tempfile.gettempdir()
        except Exception:
            is_temp = False
        metadata["origin"] = ("temp" if is_temp else "user")
        with open(os.path.join(dest, "workspace.json"), "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)
        return metadata

    def snapshot(self, workspace_id: str) -> Dict[str, Any]:
        ws_path = os.path.join(self.workspaces_dir, workspace_id)
        if not os.path.exists(ws_path):
            raise FileNotFoundError(ws_path)
        # create snapshots directory
        snaps_dir = os.path.join(ws_path, ".snapshots")
        os.makedirs(snaps_dir, exist_ok=True)
        snap_id = f"snapshot-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        snap_dir = os.path.join(snaps_dir, snap_id)
        if os.path.exists(snap_dir):
            shutil.rmtree(snap_dir)
        os.makedirs(snap_dir, exist_ok=True)
        # build manifest with file hashes
        import hashlib

        manifest = {
            "id": snap_id,
            "created_at": datetime.utcnow().isoformat() + "Z",
            "files": {},
        }
        for root, _dirs, files in os.walk(ws_path):
            # skip snapshots folder
            if os.path.commonpath([root, snaps_dir]) == snaps_dir:
                continue
            for fn in files:
                if fn == "workspace.json":
                    continue
                src = os.path.join(root, fn)
                rel = os.path.relpath(src, ws_path)
                # compute sha256
                try:
                    h = hashlib.sha256()
                    with open(src, "rb") as fh:
                        while True:
                            chunk = fh.read(8192)
                            if not chunk:
                                break
                            h.update(chunk)
                    manifest["files"][rel] = {
                        "sha256": h.hexdigest(),
                        "size": os.path.getsize(src),
                    }
                except Exception:
                    continue
        # write manifest
        with open(os.path.join(snap_dir, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2)
        # create zip
        zip_path = os.path.join(snaps_dir, f"{snap_id}.zip")
        shutil.make_archive(zip_path.replace(".zip", ""), "zip", ws_path)
        meta_path = os.path.join(ws_path, "workspace.json")
        meta = json.loads(open(meta_path, "r", encoding="utf-8").read())
        meta["active_snapshot"] = snap_id
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)
        return {"snapshot": snap_id, "manifest": manifest}

    def apply_workspace(self, workspace_id: str, force: bool = False) -> Dict[str, Any]:
        ws_path = os.path.join(self.workspaces_dir, workspace_id)
        if not os.path.exists(ws_path):
            raise FileNotFoundError(ws_path)
        meta_path = os.path.join(ws_path, "workspace.json")
        meta = json.loads(open(meta_path, "r", encoding="utf-8").read())
        status = meta.get("validation_status")
        if not force and status not in ("approved", "validated"):
            raise PermissionError("workspace not approved for apply")
        project_path = meta.get("project_path")
        backup_path = project_path + ".backup"
        if os.path.exists(backup_path):
            shutil.rmtree(backup_path)
        shutil.copytree(project_path, backup_path)
        # copy files from workspace back to project (overwrite)
        for root, _dirs, files in os.walk(ws_path):
            for fn in files:
                if fn == "workspace.json":
                    continue
                src = os.path.join(root, fn)
                rel = os.path.relpath(src, ws_path)
                dest = os.path.join(project_path, rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.copy2(src, dest)
        meta["status"] = "applied"
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)
        return {"applied": True, "workspace_id": workspace_id, "backup": backup_path}

    def list_snapshots(self, workspace_id: str):
        ws_path = os.path.join(self.workspaces_dir, workspace_id)
        if not os.path.exists(ws_path):
            raise FileNotFoundError(ws_path)
        snaps_dir = os.path.join(ws_path, ".snapshots")
        out = []
        if not os.path.exists(snaps_dir):
            return out
        for fn in os.listdir(snaps_dir):
            fpath = os.path.join(snaps_dir, fn)
            if os.path.isdir(fpath):
                meta_file = os.path.join(fpath, "manifest.json")
                meta = None
                try:
                    with open(meta_file, "r", encoding="utf-8") as fh:
                        meta = json.load(fh)
                except Exception:
                    meta = {"id": fn}
                out.append(meta)
        return out

    def rollback(self, workspace_id: str, snapshot_name: str) -> Dict[str, Any]:
        import zipfile

        ws_path = os.path.join(self.workspaces_dir, workspace_id)
        snaps_dir = os.path.join(ws_path, ".snapshots")
        snap_dir = os.path.join(snaps_dir, snapshot_name)
        zip_path = os.path.join(snaps_dir, f"{snapshot_name}.zip")
        if os.path.exists(snap_dir):
            source = snap_dir
        elif os.path.exists(zip_path):
            source = zip_path
        else:
            raise FileNotFoundError(snapshot_name)
        # extract snapshot into a temp folder and replace workspace files (preserve workspace.json)
        tmp_dir = os.path.join(self.workspaces_dir, workspace_id, "._rollback_tmp")
        if os.path.exists(tmp_dir):
            shutil.rmtree(tmp_dir)
        os.makedirs(tmp_dir, exist_ok=True)
        if os.path.isdir(source):
            # copy files from dir to tmp
            for root, _dirs, files in os.walk(source):
                for fn in files:
                    src = os.path.join(root, fn)
                    rel = os.path.relpath(src, source)
                    dest = os.path.join(tmp_dir, rel)
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    shutil.copy2(src, dest)
        else:
            with zipfile.ZipFile(source, "r") as z:
                z.extractall(tmp_dir)
        # copy extracted content back into workspace, overwrite
        for root, _dirs, files in os.walk(tmp_dir):
            for fn in files:
                src = os.path.join(root, fn)
                rel = os.path.relpath(src, tmp_dir)
                dest = os.path.join(ws_path, rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.copy2(src, dest)
        shutil.rmtree(tmp_dir)
        return {"rolled_back": True, "snapshot": snapshot_name}
