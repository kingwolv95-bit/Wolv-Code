import os
import time
from typing import Dict, Any
from ..tools.file_tools import write_file
import hashlib


def _sha256_of_file(path: str):
    try:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            while True:
                chunk = fh.read(8192)
                if not chunk:
                    break
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None


class CoderAgent:
    def __init__(self, tools: Dict[str, Any]):
        self.tools = tools

    def generate_patch(
        self, task: Dict[str, Any], context: Dict[str, Any]
    ) -> Dict[str, Any]:
        # entry
        # Apply edits into the active workspace only
        workspace_root = self.tools.get("workspace_root")
        if not workspace_root:
            raise RuntimeError("workspace_root not provided to CoderAgent tools")
        start = time.time()
        files = []
        edits = task.get("edits") or []
        # determine workspace id
        workspace_id = os.path.basename(os.path.normpath(workspace_root))
        # prepare patch metadata: deterministic id so replays are idempotent
        import json as _json

        digest_src = workspace_id + "|" + _json.dumps(edits, sort_keys=True)
        patch_id = hashlib.sha256(digest_src.encode("utf-8")).hexdigest()
        # computed patch id
        # if patch already applied according to ledger, skip applying
        pl = self.tools.get("patch_ledger")
        if pl and pl.is_applied(patch_id):
            return {
                "agent": "coder",
                "task": task,
                "files": [],
                "patch_id": patch_id,
                "files_meta": [],
                "skipped": True,
            }
        file_entries = []
        # attempt to snapshot workspace before applying
        wm = self.tools.get("workspace_manager")
        workspace_id = os.path.basename(os.path.normpath(workspace_root))
        snapshot_meta = None
        try:
            if wm:
                snapshot_meta = wm.snapshot(workspace_id)
        except Exception:
            snapshot_meta = None

        for e in edits:
            rel_path = e.get("path")
            content = e.get("content")
            target_path = rel_path
            # if client provided relative path, resolve into workspace
            if not os.path.isabs(rel_path):
                target_path = os.path.join(workspace_root, rel_path)
            try:
                # edit debug
                before_hash = None
                if os.path.exists(target_path):
                    before_hash = _sha256_of_file(target_path)
            except Exception as ex:
                print("CODER_EDIT_ERR", str(ex))
                raise
            # write file
            try:
                write_file(target_path, content)
            except Exception:
                # write error
                # attempt to rollback to snapshot if available
                if snapshot_meta and wm:
                    try:
                        wm.rollback(workspace_id, snapshot_meta.get("snapshot"))
                    except Exception:
                        pass
                raise
            after_hash = _sha256_of_file(target_path)
            file_entries.append(
                {"path": target_path, "before": before_hash, "after": after_hash}
            )
            files.append(target_path)
        duration = time.time() - start
        try:
            am = self.tools.get("agent_metrics")
            if am:
                am.record("coder", duration, True)
        except Exception:
            pass
        # record patch ledger if available
        rec = {
            "patch_id": patch_id,
            "run_id": task.get("_run_id"),
            "workspace_id": workspace_id,
            "files": file_entries,
            "applied": True,
            "snapshot": snapshot_meta.get("snapshot") if snapshot_meta else None,
        }
        try:
            if pl:
                pl.record(patch_id, rec)
        except Exception:
            pass
        out = {
            "agent": "coder",
            "task": task,
            "files": files,
            "patch_id": patch_id,
            "files_meta": file_entries,
        }
        # include context size if provided in context
        try:
            out["context_size"] = len(context.get("files", [])) if context else 0
        except Exception:
            out["context_size"] = 0
        # tools used: workspace_manager, patch_ledger, write file
        tools_used = []
        if self.tools.get("workspace_manager"):
            tools_used.append("workspace_manager")
        if pl:
            tools_used.append("patch_ledger")
        tools_used.append("file_writer")
        out["tools_used"] = tools_used
        # model used: derive from tools/provider if available
        model_used = None
        try:
            provider = self.tools.get("provider_router")
            if provider and hasattr(provider, "last_used_model"):
                model_used = provider.last_used_model
        except Exception:
            model_used = None
        out["model_used"] = model_used
        return out
