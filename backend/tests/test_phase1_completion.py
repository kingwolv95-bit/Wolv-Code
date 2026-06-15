import tempfile
import os
import shutil
import json
import uuid
from fastapi.testclient import TestClient
from app.main import app, sqlite_store

client = TestClient(app)


def test_ollama_status():
    r = client.get("/ollama/status")
    assert r.status_code == 200
    j = r.json()
    assert "ok" in j


def test_approval_request_changes_and_status():
    run_id = str(uuid.uuid4())
    rec = {
        "run_id": run_id,
        "history": [{"state": "coder", "output": {"patch_id": "px1"}}],
        "workspace_id": None,
        "status": "pending",
    }
    sqlite_store.set(f"wf:{run_id}", json.dumps(rec))
    r = client.post(
        "/approval/request-changes",
        params={"run_id": run_id, "reason": "needs work", "actor": "tester"},
    )
    assert r.status_code == 200
    s = client.get("/approval/status", params={"run_id": run_id})
    assert s.status_code == 200
    body = s.json()
    assert body.get("workflow", {}).get("status") == "changes_requested"


def test_graph_endpoints():
    tmp = tempfile.mkdtemp()
    try:
        a = os.path.join(tmp, "a.py")
        b = os.path.join(tmp, "b.py")
        with open(a, "w", encoding="utf-8") as f:
            f.write("from b import g\ndef f():\n    return g()\n")
        with open(b, "w", encoding="utf-8") as f:
            f.write("def g():\n    return 1\n")
        r = client.post("/graph/build", params={"path": tmp})
        assert r.status_code == 200
        f = client.get("/graph/files", params={"path": tmp})
        assert f.status_code == 200 and isinstance(f.json().get("files"), list)
        fn = client.get("/graph/functions", params={"path": tmp})
        assert fn.status_code == 200 and isinstance(fn.json().get("functions"), list)
        cl = client.get("/graph/classes", params={"path": tmp})
        assert cl.status_code == 200 and isinstance(cl.json().get("classes"), list)
        dep = client.get("/graph/dependencies", params={"path": tmp})
        assert dep.status_code == 200 and isinstance(
            dep.json().get("dependencies"), list
        )
    finally:
        shutil.rmtree(tmp)


def test_export_requires_approval():
    tmp = tempfile.mkdtemp()
    try:
        s = os.path.join(tmp, "ok.py")
        with open(s, "w", encoding="utf-8") as f:
            f.write("def ok():\n    return True")
        # create workspace
        resp = client.post("/workspace/create", params={"path": tmp})
        assert resp.status_code == 200
        wid = resp.json().get("workspace_id")
        ex = client.post("/workspace/export", params={"workspace_id": wid})
        assert ex.status_code == 403
    finally:
        shutil.rmtree(tmp)
