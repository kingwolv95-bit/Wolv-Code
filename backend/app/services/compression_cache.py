import hashlib
from typing import Optional
from ..storage.sqlite_store import SQLiteStore
from .repo_compressor import RepoCompressor


class CompressionCache:
    def __init__(self, store: SQLiteStore, repo_root: str):
        self.store = store
        self.repo_root = repo_root
        self.compressor = RepoCompressor(repo_root)

    def _key(self, q: str, top_k: int):
        h = hashlib.sha256(f"{q}|{top_k}".encode("utf-8")).hexdigest()
        return f"compress:{h}"

    def get(self, q: str, top_k: int = 5) -> Optional[str]:
        k = self._key(q, top_k)
        v = self.store.get(k)
        return v

    def set(self, q: str, top_k: int, text: str):
        k = self._key(q, top_k)
        self.store.set(k, text)

    def compress_and_cache(self, q: str, retriever, top_k: int = 5) -> str:
        existing = self.get(q, top_k)
        if existing:
            return existing
        text = self.compressor.compress_top_files(retriever, q, top_k=top_k)
        try:
            self.set(q, top_k, text)
        except Exception as e:
            import logging

            logging.exception("Failed to write compression cache")
        return text
