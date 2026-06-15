import sys
import pathlib

# Ensure the `backend` directory is on sys.path so tests can import `app` package
ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
