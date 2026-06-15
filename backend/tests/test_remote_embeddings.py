import tempfile
import os
import sys
import pathlib

# ensure repo root is on sys.path so `backend` package imports work during tests
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from backend.app.core.embedding_factory import EmbeddingFactory


class FakeClient:
    def __init__(self, dim=16):
        self.dim = dim

    def embed(self, texts):
        # deterministic pseudo-embeddings: sum of ords mod dim
        vecs = []
        for t in texts:
            v = [0.0] * self.dim
            s = sum(ord(c) for c in t)
            for i in range(self.dim):
                v[i] = ((s + i) % 100) / 100.0
            vecs.append(v)
        return vecs


def test_remote_adapter_index_and_query(monkeypatch):
    with tempfile.TemporaryDirectory() as td:
        storage = os.path.join(td, "emb.json")

        # Monkeypatch NomicEmbeddingClient to use FakeClient
        from backend.app.core import remote_embeddings

        monkeypatch.setattr(
            remote_embeddings, "NomicEmbeddingClient", lambda api: FakeClient(dim=8)
        )

        ef = EmbeddingFactory(storage, model_name="nomic-test")
        adapter = ef.get_adapter()

        # index two documents
        adapter.index("file1.py", "def foo():\n    return 1")
        adapter.index("file2.py", "def bar():\n    return 2")

        # query for a term similar to file1
        results = adapter.query("foo function", top_k=2)
        assert isinstance(results, list)
        assert len(results) >= 1
        # ensure results contain file paths
        paths = [p for p, _ in results]
        assert any(p.endswith("file1.py") or p.endswith("file2.py") for p in paths)
