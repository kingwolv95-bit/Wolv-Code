import json
import uuid
from fastapi.testclient import TestClient
from app.main import app, sqlite_store

client = TestClient(app)


def test_approval_preview_and_approve():
    run_id = str(uuid.uuid4())
    # craft a workflow record with coder output
    rec = {
        "run_id": run_id,
        "history": [
            {"state": "coder", "output": {"patch_id": "p1", "snapshot": "snap1"}}
        ],
        "workspace_id": None,
        "status": "pending",
    }
    sqlite_store.set(f"wf:{run_id}", json.dumps(rec))
    r = client.get("/approval/preview", params={"run_id": run_id})
    assert r.status_code == 200
    assert r.json().get("coder_output")
    a = client.post("/approval/approve", params={"run_id": run_id, "actor": "tester"})
    assert a.status_code == 200
    audit = client.get("/approval/audit", params={"run_id": run_id})
    assert audit.status_code == 200
    assert isinstance(audit.json().get("entries"), list)


def test_approval_reject():
    run_id = str(uuid.uuid4())
    rec = {
        "run_id": run_id,
        "history": [{"state": "coder", "output": {"patch_id": "p2"}}],
        "workspace_id": None,
        "status": "pending",
    }
    sqlite_store.set(f"wf:{run_id}", json.dumps(rec))
    r = client.post("/approval/reject", params={"run_id": run_id, "reason": "bad"})
    assert r.status_code == 200
    audit = client.get("/approval/audit", params={"run_id": run_id})
    assert audit.status_code == 200
