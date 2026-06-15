import os
import difflib
from typing import List, Tuple


def unified_diff_files(a_path: str, b_path: str) -> List[str]:
    with open(a_path, "r", encoding="utf-8", errors="ignore") as fa:
        a_lines = fa.readlines()
    with open(b_path, "r", encoding="utf-8", errors="ignore") as fb:
        b_lines = fb.readlines()
    return list(difflib.unified_diff(a_lines, b_lines, fromfile=a_path, tofile=b_path))


def diff_directories(dir_a: str, dir_b: str) -> List[Tuple[str, List[str]]]:
    diffs = []
    for root, _dirs, files in os.walk(dir_b):
        for fn in files:
            b_file = os.path.join(root, fn)
            rel = os.path.relpath(b_file, dir_b)
            a_file = os.path.join(dir_a, rel)
            if os.path.exists(a_file):
                d = unified_diff_files(a_file, b_file)
                if d:
                    diffs.append((rel, d))
            else:
                # new file
                with open(b_file, "r", encoding="utf-8", errors="ignore") as fb:
                    lines = fb.readlines()
                header = [f"+++ {rel}\n"]
                diffs.append((rel, header + lines))
    return diffs
