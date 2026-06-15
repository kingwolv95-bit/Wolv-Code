import tempfile
import os
import shutil
from fastapi.testclient import TestClient
from app.main import app, index_manager, symbol_indexer, dependency_manager
from app.tools.retrieval import HybridRetriever

client = TestClient(app)


def test_incremental_index_and_symbol_and_graph_and_bundles():
    tmp = tempfile.mkdtemp()
    try:
        # create sample files
        a = os.path.join(tmp, "a.py")
        b = os.path.join(tmp, "b.py")
        with open(a, "w", encoding="utf-8") as f:
            f.write("def foo():\n    return 1\n")
        with open(b, "w", encoding="utf-8") as f:
            f.write("from a import foo\n\ndef bar():\n    return foo()\n")
        # run incremental index
        res = index_manager.incremental_index()
        assert "a.py" in "".join(res.get("changed", [])) or res.get("changed")
        # index symbols
        sa = symbol_indexer.index_file(a)
        sb = symbol_indexer.index_file(b)
        assert sa.get("functions")
        assert sb.get("imports")
        # build dependency graph
        g = dependency_manager.build()
        assert g.get("nodes") > 0

        # rank example using a dummy embedding store
        class DummyStore:
            def query(self, q, top_k=10):
                return []

        retr = HybridRetriever(
            DummyStore(),
            tmp,
            symbol_indexer=symbol_indexer,
            dependency_manager=dependency_manager,
        )
        rank = retr.query_with_explanations("foo", top_k=5)
        assert isinstance(rank, list)
        # bundles
        from app.services.context_bundler import ContextBundler

        bundler = ContextBundler(tmp)
        with open(a, "r", encoding="utf-8") as f:
            src = f.read()
        fb = bundler.file_bundle("a.py", src)
        funcs = bundler.function_bundles("a.py", src)
        assert fb.get("tokens") > 0
        assert len(funcs) > 0
    finally:
        try:
            shutil.rmtree(tmp)
        except Exception:
            pass
