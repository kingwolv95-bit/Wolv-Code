from typing import Optional
import os
from .embedding_adapter import EmbeddingAdapter
from .ollama_embeddings import OllamaEmbeddingClient
from ..core.remote_embeddings import NomicEmbeddingClient
from ..tools.embedding import EmbeddingStore
import json
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class EmbeddingFactory:
    def __init__(self, storage_path: str, model_name: Optional[str] = None):
        self.storage_path = storage_path
        self.model_name = model_name or os.environ.get("EMBEDDING_MODEL", "local")
        self.adapter = None

    def get_adapter(self):
        if self.adapter:
            return self.adapter

        # Ollama embeddings
        if "ollama" in self.model_name.lower():
            base = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
            client = OllamaEmbeddingClient(base, model=self.model_name)
            return self._make_remote_adapter(client)

        # Nomic / remote embeddings
        if "nomic" in self.model_name.lower():
            api = os.environ.get("NOMIC_API_URL", "http://localhost:8080")
            client = NomicEmbeddingClient(api)
            return self._make_remote_adapter(client)

        # Fallback to local TF-IDF
        self.adapter = EmbeddingAdapter(self.storage_path)
        return self.adapter

    def _make_remote_adapter(self, client):
        class RemoteAdapter:
            def __init__(self, client, storage_path):
                self.client = client
                self.local = EmbeddingStore(storage_path)
                self.remote_path = storage_path + ".remote.json"
                self.remote_index = self._load_remote()

            def _load_remote(self):
                if os.path.exists(self.remote_path):
                    try:
                        with open(self.remote_path, "r") as f:
                            return json.load(f)
                    except Exception:
                        return {}
                return {}

            def _save_remote(self):
                with open(self.remote_path, "w") as f:
                    json.dump(self.remote_index, f)

            def index(self, path, content):
                self.local.index(path, content)
                try:
                    vecs = self.client.embed([content])
                    if vecs and len(vecs) > 0:
                        self.remote_index[path] = list(map(float, vecs[0]))
                        self._save_remote()
                except Exception:
                    pass

            def query(self, text, top_k=5):
                results = []
                try:
                    qv = self.client.embed([text])[0]
                    if self.remote_index:
                        paths = list(self.remote_index.keys())
                        mat = np.array([self.remote_index[p] for p in paths])
                        qarr = np.array(qv).reshape(1, -1)
                        sims = cosine_similarity(qarr, mat)[0]
                        idx = np.argsort(-sims)[:top_k]
                        for i in idx:
                            if sims[i] > 0:
                                results.append((paths[i], float(sims[i])))
                except Exception:
                    pass
                # Merge local results
                try:
                    local = self.local.query(text, top_k=top_k)
                    existing = {p for p, _ in results}
                    for p, s in local:
                        if p not in existing:
                            results.append((p, float(s * 0.6)))
                except Exception:
                    pass
                results.sort(key=lambda x: -x[1])
                return results[:top_k]

        self.adapter = RemoteAdapter(client, self.storage_path)
        return self.adapter