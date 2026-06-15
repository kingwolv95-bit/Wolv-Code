import os
from .project_scanner import ProjectScanner
from .indexer import Indexer
from typing import Dict, Any


class IndexManager:
    def __init__(
        self, repo_root: str, index_path: str, embedding_path: str, adapter=None
    ):
        self.repo_root = repo_root
        self.scanner = ProjectScanner(repo_root, index_path)
        self.indexer = Indexer(repo_root, embedding_path, adapter)

    def incremental_index(self) -> Dict[str, Any]:
        res = self.scanner.scan()
        changed = res.get("changed", {})
        deleted = res.get("deleted", {})
        # selective reindexing
        if changed:
            paths = list(changed.keys())
            self.indexer.index_files(paths)
        # attempt to remove deleted from embedding store if supported
        if deleted:
            try:
                store = self.indexer.store
                for p in deleted.keys():
                    rel = os.path.relpath(p, self.repo_root)
                    # naive removal: rebuild store without deleted docs
                    if hasattr(store, "paths"):
                        if rel in store.paths:
                            idx = store.paths.index(rel)
                            store.paths.pop(idx)
                            store.docs.pop(idx)
                            store.vectorizer = None
                            store.vectors = None
                            store._save()
            except Exception as e:
                import logging

                logging.exception("IndexManager: failed cleaning deleted entries")
        return {"changed": list(changed.keys()), "deleted": list(deleted.keys())}
