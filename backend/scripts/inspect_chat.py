import sys
import importlib
import inspect

sys.path.insert(0, r"D:/projects/Next Projects/final project/final project/Wolv Coder")
try:
    m = importlib.import_module("app.services.chat_service")
    print("MODULE FILE:", m.__file__)
    print(inspect.getsource(m))
except Exception:
    import traceback

    traceback.print_exc()
