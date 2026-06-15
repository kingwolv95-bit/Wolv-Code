import os
import hashlib
import json
from typing import Dict
from ..tools.file_tools import search_files, read_file


def file_hash(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            c = f.read(8192)
            if not c:
                break
            h.update(c)
    return h.hexdigest()


class ProjectScanner:
    def __init__(self, root: str, index_path: str):
        self.root = root
        self.index_path = index_path
        os.makedirs(os.path.dirname(index_path), exist_ok=True)
        self.index = self._load_index()

    def _load_index(self) -> Dict:
        if os.path.exists(self.index_path):
            try:
                return json.loads(open(self.index_path, "r", encoding="utf-8").read())
            except Exception:
                return {}
        return {}

    def _save_index(self):
        with open(self.index_path, "w", encoding="utf-8") as f:
            json.dump(self.index, f, indent=2)

    def scan(self) -> Dict[str, Dict]:
        files = search_files(self.root, exts=[".py", ".js", ".ts", ".json", ".md"])
        changed = {}
        for p in files:
            h = file_hash(p)
            prev = self.index.get(p)
            if not prev or prev.get("hash") != h:
                content = read_file(p)
                self.index[p] = {"hash": h, "size": len(content)}
                changed[p] = {"hash": h, "size": len(content)}
        # detect deleted files
        deleted = {}
        known = list(self.index.keys())
        for p in known:
            if not os.path.exists(p):
                deleted[p] = self.index.pop(p, None)

        if changed or deleted:
            self._save_index()
        return {"changed": changed, "deleted": deleted}
