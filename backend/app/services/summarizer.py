import os
from typing import Dict, Any
from ..tools.ast_tools import extract_functions_and_classes


class ProjectSummarizer:
    def __init__(self, repo_root: str):
        self.repo_root = repo_root

    def summarize(self) -> Dict[str, Any]:
        summary = {"files": 0, "functions": 0, "classes": 0, "modules": []}
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                if fn.endswith(".py"):
                    p = os.path.join(root, fn)
                    try:
                        with open(p, "r", encoding="utf-8", errors="ignore") as f:
                            src = f.read()
                        info = extract_functions_and_classes(src)
                        summary["files"] += 1
                        summary["functions"] += len(info.get("functions", []))
                        summary["classes"] += len(info.get("classes", []))
                        summary["modules"].append(
                            {
                                "path": os.path.relpath(p, self.repo_root),
                                "functions": len(info.get("functions", [])),
                                "classes": len(info.get("classes", [])),
                            }
                        )
                    except Exception:
                        continue
        return summary
