import os
from typing import List, Optional


def read_file(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def write_file(path: str, content: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def search_files(root: str, exts: Optional[List[str]] = None) -> List[str]:
    results = []
    for dirpath, _dirs, files in os.walk(root):
        for fn in files:
            if not exts or any(fn.endswith(e) for e in exts):
                results.append(os.path.join(dirpath, fn))
    return results
