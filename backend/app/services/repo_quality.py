import os
import ast
from typing import Dict, Any, List


class RepoQuality:
    def __init__(self, repo_root: str):
        self.repo_root = repo_root

    def find_todos(self) -> List[Dict[str, Any]]:
        todos = []
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                if fn.endswith((".py", ".js", ".ts")):
                    p = os.path.join(root, fn)
                    try:
                        with open(p, "r", encoding="utf-8", errors="ignore") as fh:
                            for i, line in enumerate(fh, start=1):
                                if "TODO" in line or "FIXME" in line:
                                    todos.append(
                                        {"file": p, "line": i, "text": line.strip()}
                                    )
                    except Exception:
                        continue
        return todos

    def long_functions(self, threshold: int = 200) -> List[Dict[str, Any]]:
        long_funcs = []
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                if not fn.endswith(".py"):
                    continue
                p = os.path.join(root, fn)
                try:
                    src = open(p, "r", encoding="utf-8", errors="ignore").read()
                    tree = ast.parse(src)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            start = node.lineno
                            end = getattr(node, "end_lineno", None)
                            if end is None:
                                # best-effort compute
                                end = start + len(node.body)
                            length = end - start
                            if length >= threshold:
                                long_funcs.append(
                                    {
                                        "file": p,
                                        "name": node.name,
                                        "lines": length,
                                        "lineno": start,
                                    }
                                )
                except Exception:
                    continue
        return long_funcs

    def nesting_issues(self, threshold: int = 4) -> List[Dict[str, Any]]:
        issues = []
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                if not fn.endswith(".py"):
                    continue
                p = os.path.join(root, fn)
                try:
                    src = open(p, "r", encoding="utf-8", errors="ignore").read()
                    tree = ast.parse(src)
                    for node in ast.walk(tree):
                        if isinstance(
                            node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
                        ):
                            max_depth = self._max_nesting(node)
                            if max_depth >= threshold:
                                name = getattr(node, "name", "<anon>")
                                issues.append(
                                    {"file": p, "symbol": name, "nesting": max_depth}
                                )
                except Exception:
                    continue
        return issues

    def _max_nesting(self, node) -> int:
        maxd = 0

        def rec(n, d=0):
            nonlocal maxd
            maxd = max(maxd, d)
            for child in ast.iter_child_nodes(n):
                if isinstance(
                    child, (ast.If, ast.For, ast.While, ast.Try, ast.With, ast.AsyncFor)
                ):
                    rec(child, d + 1)
                else:
                    rec(child, d)

        rec(node, 0)
        return maxd

    def suggestions(self) -> Dict[str, Any]:
        todos = self.find_todos()
        longs = self.long_functions()
        nest = self.nesting_issues()
        suggestions = []
        for f in longs:
            suggestions.append(
                {
                    "file": f["file"],
                    "issue": "long_function",
                    "detail": f"Function {f['name']} has {f['lines']} lines; consider splitting",
                }
            )
        for n in nest:
            suggestions.append(
                {
                    "file": n["file"],
                    "issue": "deep_nesting",
                    "detail": f"Symbol {n['symbol']} has nesting {n['nesting']}; consider refactoring",
                }
            )
        for t in todos:
            suggestions.append(
                {"file": t["file"], "issue": "todo", "detail": t["text"]}
            )
        return {
            "todos": len(todos),
            "long_functions": len(longs),
            "nesting": len(nest),
            "suggestions": suggestions,
        }
