import sys
import os
import traceback
from pathlib import Path

backend_dir = Path(__file__).resolve().parents[2] / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))
from app.core.embedding_factory import EmbeddingFactory
from app.services.indexer import Indexer
from app.tools.retrieval import HybridRetriever

DATA_DIR = os.path.abspath("data")
emb_path = os.path.join(DATA_DIR, "indexes", "verify_embeddings.json")
try:
    os.makedirs(os.path.dirname(emb_path), exist_ok=True)
    ef = EmbeddingFactory(emb_path)
    adapter = ef.get_adapter()
    print("Adapter type:", type(adapter).__name__)
    # find a few files to index
    files = []
    for root, _dirs, fns in os.walk(str(Path.cwd())):
        for fn in fns:
            if fn.endswith((".py", ".md")):
                files.append(os.path.join(root, fn))
        if len(files) >= 5:
            break
    print("Indexing files:", files[:5])
    idx = Indexer(str(Path.cwd()), emb_path, adapter)
    idx.index_files(files[:5])
    store = adapter.store if hasattr(adapter, "store") else adapter
    retriever = HybridRetriever(store, str(Path.cwd()))
    queries = ["def", "class", "import", "TODO"]
    for q in queries:
        print("\nQUERY:", q)
        print("HYBRID:", retriever.query(q, top_k=5))
        print("KEYWORD:", retriever.keyword_search(q, top_k=5))
        print("SYMBOL:", retriever.symbol_search(q, top_k=5))
        print("PATH:", retriever.path_search(q, top_k=5))
        print("SEMANTIC:", retriever.semantic_search(q, top_k=5))
except Exception:
    print("ERROR", traceback.format_exc())
