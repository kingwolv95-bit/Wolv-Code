import os
from typing import Dict, Any
from ..tools.ast_tools import extract_functions_and_classes


class RepoSummaries:
    def __init__(self, repo_root: str):
        self.repo_root = repo_root

    def function_summaries(self) -> Dict[str, Any]:
        out = {}
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                if fn.endswith(".py"):
                    p = os.path.join(root, fn)
                    try:
                        src = open(p, "r", encoding="utf-8", errors="ignore").read()
                        info = extract_functions_and_classes(src)
                        for f in info.get("functions", []):
                            key = (
                                f"{os.path.relpath(p, self.repo_root)}::{f.get('name')}"
                            )
                            out[key] = {
                                "name": f.get("name"),
                                "source": f.get("source")[:400],
                            }
                    except Exception:
                        continue
        return out

    def class_summaries(self) -> Dict[str, Any]:
        out = {}
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                if fn.endswith(".py"):
                    p = os.path.join(root, fn)
                    try:
                        src = open(p, "r", encoding="utf-8", errors="ignore").read()
                        info = extract_functions_and_classes(src)
                        for c in info.get("classes", []):
                            key = (
                                f"{os.path.relpath(p, self.repo_root)}::{c.get('name')}"
                            )
                            out[key] = {
                                "name": c.get("name"),
                                "source": c.get("source")[:400],
                            }
                    except Exception:
                        continue
        return out

    def module_summary(self) -> Dict[str, Any]:
        # simple module-level summary: file path and first 400 chars
        out = {}
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                if fn.endswith(".py"):
                    p = os.path.join(root, fn)
                    try:
                        src = open(p, "r", encoding="utf-8", errors="ignore").read()
                        out[os.path.relpath(p, self.repo_root)] = src[:400]
                    except Exception:
                        continue
        return out
