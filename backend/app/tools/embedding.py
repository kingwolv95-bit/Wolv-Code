import os
import json
from typing import List, Tuple

# lazy sklearn usage to avoid heavy imports during test collection
TfidfVectorizer = None
cosine_similarity = None
np = None
_SKLEARN_ENABLED = False
from collections import Counter
import math


class EmbeddingStore:
    """Simple TF-IDF based embedding store used as a local fallback for embedding operations."""

    def __init__(self, storage_path: str):
        os.makedirs(os.path.dirname(storage_path), exist_ok=True)
        self.storage_path = storage_path
        self.docs = []
        self.paths = []
        self.vectorizer = None
        self.vectors = None
        self._load()

    def _load(self):
        if os.path.exists(self.storage_path):
            try:
                data = json.loads(open(self.storage_path, "r", encoding="utf-8").read())
                self.docs = data.get("docs", [])
                self.paths = data.get("paths", [])
            except Exception:
                import logging

                logging.exception("EmbeddingStore: failed to load storage file")
                self.docs = []
                self.paths = []

    def _save(self):
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump({"docs": self.docs, "paths": self.paths}, f)

    def index(self, path: str, content: str):
        self.paths.append(path)
        self.docs.append(content)
        self.vectorizer = None
        self.vectors = None
        self._save()

    def _ensure_vectors(self):
        if self.vectorizer is None:
            # attempt to lazily enable sklearn vectorizer if available
            global TfidfVectorizer, cosine_similarity, np, _SKLEARN_ENABLED
            if not _SKLEARN_ENABLED:
                try:
                    from sklearn.feature_extraction.text import TfidfVectorizer as _TV
                    from sklearn.metrics.pairwise import cosine_similarity as _cs
                    import numpy as _np

                    TfidfVectorizer = _TV
                    cosine_similarity = _cs
                    np = _np
                    _SKLEARN_ENABLED = True
                except Exception:
                    import logging

                    logging.exception("EmbeddingStore: sklearn not available")
                    _SKLEARN_ENABLED = False
            if _SKLEARN_ENABLED and TfidfVectorizer is not None:
                self.vectorizer = TfidfVectorizer(max_features=4096)
                if self.docs:
                    self.vectors = self.vectorizer.fit_transform(self.docs)
                else:
                    self.vectors = None
            else:
                # simple token frequency vectors
                self.vectorizer = "simple"
                self.vectors = [self._doc_vector(d) for d in self.docs]

    def query(self, text: str, top_k: int = 5) -> List[Tuple[str, float]]:
        self._ensure_vectors()
        if self.vectors is None:
            return []
        if _SKLEARN_ENABLED and self.vectorizer != "simple":
            qv = self.vectorizer.transform([text])
            sims = cosine_similarity(qv, self.vectors)[0]
            idx = np.argsort(-sims)[:top_k]
            return [(self.paths[i], float(sims[i])) for i in idx if sims[i] > 0]
        # fallback cosine over simple token counts
        qv = self._doc_vector(text)
        scores = []
        for i, dv in enumerate(self.vectors):
            sim = self._cosine(qv, dv)
            scores.append((i, sim))
        scores.sort(key=lambda x: -x[1])
        out = []
        for i, s in scores[:top_k]:
            if s > 0:
                out.append((self.paths[i], float(s)))
        return out

    def _doc_vector(self, text: str):
        # simple token count vector as dict
        toks = [t for t in text.split() if t]
        return Counter(toks)

    def _cosine(self, a, b):
        # a,b are Counters
        if not a or not b:
            return 0.0
        num = 0.0
        for k, v in a.items():
            num += v * b.get(k, 0)
        denom = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(
            sum(v * v for v in b.values())
        )
        if denom == 0:
            return 0.0
        return num / denom
