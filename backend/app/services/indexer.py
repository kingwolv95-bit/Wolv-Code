import os
from typing import List, Optional
from ..tools.embedding import EmbeddingStore


class Indexer:
    def __init__(
        self,
        repo_root: str,
        storage_path: str,
        embedding_adapter: Optional[object] = None,
    ):
        self.repo_root = repo_root
        self.storage_path = storage_path
        os.makedirs(os.path.dirname(storage_path), exist_ok=True)
        self.store = EmbeddingStore(storage_path)
        # optional adapter (remote or alternate embedding backends)
        self.adapter = embedding_adapter

    def index_files(self, paths: List[str]):
        from ..tools.ast_tools import chunk_python_source

        for p in paths:
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                rel = os.path.relpath(p, self.repo_root)
                # For python files, chunk by function/class/module to preserve boundaries
                if p.endswith(".py"):
                    chunks = chunk_python_source(rel, content)
                    for key, txt in chunks:
                        try:
                            self.store.index(key, txt)
                        except Exception as e:
                            import logging

                            logging.exception("Indexer: failed to index key")
                        if self.adapter:
                            try:
                                self.adapter.index(key, txt)
                            except Exception as e:
                                import logging

                                logging.exception("Indexer: failed to process document")
                else:
                    # index whole file for non-py files
                    try:
                        self.store.index(rel, content)
                    except Exception as e:
                        import logging

                        logging.exception("Indexer: unexpected error indexing file")
                    if self.adapter:
                        try:
                            self.adapter.index(rel, content)
                        except Exception as e:
                            import logging

                            logging.exception("Indexer: failed during indexing run")
            except Exception:
                continue
