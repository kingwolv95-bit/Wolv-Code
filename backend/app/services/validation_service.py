import os
import ast
from typing import Dict, Any, List
import importlib.util
from ..tools.validation import run_flake8


class ValidationService:
    def __init__(self, project_path: str):
        self.project_path = project_path

    def _collect_py_files(self) -> List[str]:
        out = []
        for root, _dirs, files in os.walk(self.project_path):
            for fn in files:
                if fn.endswith(".py"):
                    out.append(os.path.join(root, fn))
        return out

    def syntax_check(self) -> Dict[str, Any]:
        from ..tools.validation import validate_python_file

        files = self._collect_py_files()
        res = [validate_python_file(p) for p in files]
        return {"files": len(files), "results": res}

    def dependency_check(self) -> Dict[str, Any]:
        # simple import resolution: find top-level module spec
        missing = []
        files = self._collect_py_files()
        seen = set()
        for p in files:
            try:
                src = open(p, "r", encoding="utf-8", errors="ignore").read()
                tree = ast.parse(src)
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            name = alias.name.split(".")[0]
                            if name not in seen:
                                seen.add(name)
                                if importlib.util.find_spec(name) is None:
                                    missing.append({"file": p, "module": name})
                    if isinstance(node, ast.ImportFrom):
                        mod = (node.module or "").split(".")[0]
                        if mod and mod not in seen:
                            seen.add(mod)
                            if importlib.util.find_spec(mod) is None:
                                missing.append({"file": p, "module": mod})
            except Exception:
                continue
        return {"missing_modules": missing}

    def lint(self) -> Dict[str, Any]:
        try:
            return run_flake8(self.project_path)
        except Exception as e:
            return {"error": str(e)}

    def validate_all(self) -> Dict[str, Any]:
        return {
            "syntax": self.syntax_check(),
            "dependencies": self.dependency_check(),
            "lint": self.lint(),
        }
