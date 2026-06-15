import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parents[2] / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))
import importlib

main = importlib.import_module("app.main")
app = main.app
print("APP_TITLE:", getattr(app, "title", None))
for r in app.routes:
    print(r.path, list(getattr(r, "methods", [])), getattr(r, "name", None))
from fastapi.testclient import TestClient

c = TestClient(app)
r = c.get("/health")
print("HEALTH:", r.status_code, r.json())
print("SERVICES:")
for name in [
    "workspace_manager",
    "model_factory",
    "provider_router",
    "sqlite_store",
    "memory_manager",
    "memory_v2",
    "observability",
    "indexer",
    "retriever",
    "embedding_adapter",
]:
    print(name, getattr(main, name, None) is not None)
