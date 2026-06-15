import traceback
import importlib

try:
    m = importlib.import_module("app.storage.sqlite_store")
    print("ok", hasattr(m, "SQLiteStore"))
    print("file", getattr(m, "__file__", None))
    print("attrs", dir(m)[:40])
except Exception:
    traceback.print_exc()
