import ast
import os
from typing import Dict, Any, List


class CodeSmells:
    def __init__(self, repo_root: str):
        self.repo_root = repo_root

    def long_parameter_lists(self, threshold: int = 5) -> List[Dict[str, Any]]:
        res = []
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
                            params = (
                                len(node.args.args)
                                + (1 if node.args.vararg else 0)
                                + (1 if node.args.kwarg else 0)
                            )
                            if params > threshold:
                                res.append(
                                    {"file": p, "function": node.name, "params": params}
                                )
                except Exception:
                    continue
        return res

    def magic_numbers(self) -> List[Dict[str, Any]]:
        res = []
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                if not fn.endswith(".py"):
                    continue
                p = os.path.join(root, fn)
                try:
                    src = open(p, "r", encoding="utf-8", errors="ignore").read()
                    tree = ast.parse(src)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Constant) and isinstance(
                            node.value, (int, float)
                        ):
                            # ignore small ints and 0/1
                            if abs(node.value) > 10:
                                res.append(
                                    {
                                        "file": p,
                                        "value": node.value,
                                        "lineno": getattr(node, "lineno", None),
                                    }
                                )
                except Exception:
                    continue
        return res

    def suggestions(self) -> Dict[str, Any]:
        long_params = self.long_parameter_lists()
        magics = self.magic_numbers()
        sugg = []
        for lp in long_params:
            sugg.append(
                {
                    "file": lp["file"],
                    "issue": "long_parameter_list",
                    "detail": f"Function {lp['function']} has {lp['params']} params",
                }
            )
        for m in magics[:50]:
            sugg.append(
                {
                    "file": m["file"],
                    "issue": "magic_number",
                    "detail": f"Magic number {m['value']} at line {m.get('lineno')}",
                }
            )
        return {
            "long_parameter_lists": len(long_params),
            "magic_numbers": len(magics),
            "suggestions": sugg,
        }
