"""Run quick local sanity checks for the workspace.

Usage:
    python scripts/run_checks.py /path/to/project
"""

import sys
import os
from app.services.project_scanner import ProjectScanner
from app.services.indexer import Indexer


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/run_checks.py /path/to/project")
        sys.exit(1)
    path = sys.argv[1]
    data_dir = os.path.abspath(os.path.join(os.getcwd(), "..", "data"))
    os.makedirs(data_dir, exist_ok=True)
    idx_file = os.path.join(data_dir, "indexes", "index.json")
    print("Scanning", path)
    ps = ProjectScanner(path, idx_file)
    changed = ps.scan()
    print("Changed files:", len(changed))
    print("Indexing...")
    emb_path = os.path.join(data_dir, "indexes", "embeddings.json")
    idx = Indexer(path, emb_path)
    files = [os.path.join(path, p) for p in changed.keys()]
    if not files:
        # do full index
        for root, _dirs, fns in os.walk(path):
            for fn in fns:
                if fn.endswith((".py", ".js", ".ts", ".md", ".json")):
                    files.append(os.path.join(root, fn))
    idx.index_files(files)
    print("Done. Indexed", len(files))


if __name__ == "__main__":
    main()
