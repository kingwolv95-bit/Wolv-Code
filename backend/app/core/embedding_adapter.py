from typing import List, Tuple, Optional
from ..tools.embedding import EmbeddingStore
import os


class EmbeddingAdapter:
    """Pluggable embedding adapter. Default uses local TF-IDF EmbeddingStore.

    Later implementations can subclass this to call external embedding APIs.
    """

    def __init__(self, storage_path: str, backend: Optional[str] = None):
        self.backend = backend or os.environ.get("EMBEDDING_MODEL")
        self.store = EmbeddingStore(storage_path)

    def index(self, path: str, content: str):
        # store as relative path key
        self.store.index(path, content)

    def query(self, text: str, top_k: int = 5) -> List[Tuple[str, float]]:
        return self.store.query(text, top_k=top_k)
