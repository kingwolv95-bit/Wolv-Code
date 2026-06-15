from typing import List, Dict
from ..tools.ast_tools import chunk_python_source


class ContextBundler:
    def __init__(self, repo_root: str, token_budget: int = 1500):
        self.repo_root = repo_root
        self.token_budget = token_budget

    def _approx_tokens(self, text: str) -> int:
        return max(1, len(text) // 4)

    def file_bundle(self, path: str, src: str) -> Dict:
        tokens = self._approx_tokens(src)
        return {"type": "file", "path": path, "text": src, "tokens": tokens}

    def function_bundles(self, path: str, src: str) -> List[Dict]:
        chunks = chunk_python_source(path, src)
        out = []
        for key, txt in chunks:
            if "function" in key:
                out.append(
                    {
                        "type": "function",
                        "key": key,
                        "text": txt,
                        "tokens": self._approx_tokens(txt),
                    }
                )
        return out

    def class_bundles(self, path: str, src: str) -> List[Dict]:
        chunks = chunk_python_source(path, src)
        out = []
        for key, txt in chunks:
            if "class" in key:
                out.append(
                    {
                        "type": "class",
                        "key": key,
                        "text": txt,
                        "tokens": self._approx_tokens(txt),
                    }
                )
        return out

    def module_bundle(self, path: str, src: str) -> Dict:
        chunks = chunk_python_source(path, src)
        for key, txt in chunks:
            if "module" in key:
                return {
                    "type": "module",
                    "key": key,
                    "text": txt,
                    "tokens": self._approx_tokens(txt),
                }
        return {
            "type": "module",
            "key": f"{path}::module",
            "text": src,
            "tokens": self._approx_tokens(src),
        }
