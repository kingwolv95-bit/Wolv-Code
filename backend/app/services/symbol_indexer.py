import os
import json
from typing import Dict, Any, List
from ..tools.ast_tools import extract_functions_and_classes


class SymbolIndexer:
    def __init__(self, repo_root: str, store):
        self.repo_root = repo_root
        self.store = store

    def index_file(self, path: str) -> Dict[str, Any]:
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                src = f.read()
        except Exception:
            return {}
        try:
            rel = os.path.relpath(path, self.repo_root)
        except Exception:
            rel = os.path.basename(path)
        info = extract_functions_and_classes(src)
        # extract imports
        imports = []
        try:
            import ast

            tree = ast.parse(src)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                if isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.append(node.module)
        except Exception:
            pass
        rec = {
            "path": rel,
            "functions": info.get("functions", []),
            "classes": info.get("classes", []),
            "imports": imports,
        }
        try:
            self.store.set(f"sym:{rel}", json.dumps(rec))
            # update inverted index
            idx_raw = self.store.get("symbol_index")
            idx = json.loads(idx_raw) if idx_raw else {}
            for f in rec.get("functions", []):
                name = f.get("name")
                lst = idx.setdefault(name, [])
                if rel not in lst:
                    lst.append(rel)
            for c in rec.get("classes", []):
                name = c.get("name")
                lst = idx.setdefault(name, [])
                if rel not in lst:
                    lst.append(rel)
            for mod in imports:
                lst = idx.setdefault(mod, [])
                if rel not in lst:
                    lst.append(rel)
            self.store.set("symbol_index", json.dumps(idx))
        except Exception:
            pass
        return rec

    def get_symbols(self, relpath: str) -> Dict[str, Any]:
        raw = self.store.get(f"sym:{relpath}")
        if not raw:
            return {}
        try:
            return json.loads(raw)
        except Exception:
            return {}

    def search_symbol(self, name: str) -> List[str]:
        raw = self.store.get("symbol_index")
        if not raw:
            return []
        try:
            idx = json.loads(raw)
            return idx.get(name, [])
        except Exception:
            return []
