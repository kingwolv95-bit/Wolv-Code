import sys
import os
import json
import tempfile
import shutil
from pathlib import Path

backend_dir = Path(__file__).resolve().parents[2] / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))
import importlib

main = importlib.import_module("app.main")
app = main.app
from fastapi.testclient import TestClient

client = TestClient(app)
# create temp project
proj = tempfile.mkdtemp(prefix="lgproj_")
with open(os.path.join(proj, "bad.py"), "w", encoding="utf-8") as f:
    f.write("def broken(:\n    pass")
# create workspace via endpoint
cw = client.post("/workspace/create", params={"path": proj})
print("create resp", cw.status_code, cw.json())
wsid = cw.json().get("workspace_id")
# run workflow state_run with workspace_id
task = {
    "intent": "edit",
    "summary": "fix syntax",
    "edits": [{"path": "bad.py", "content": "def fixed():\n    return True"}],
}
resp = client.post("/workflow/state_run", json=task, params={"workspace_id": wsid})
print("status", resp.status_code)
print(json.dumps(resp.json(), indent=2))
# cleanup
shutil.rmtree(proj)
