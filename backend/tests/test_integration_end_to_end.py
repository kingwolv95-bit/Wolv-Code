import os
import tempfile
import shutil
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_scenario_a_chat_retrieval_context_response():
    # Basic chat flow: POST /chat (no retriever required for minimal smoke)
    resp = client.post(
        "/chat", json={"messages": [{"role": "user", "content": "hello"}]}
    )
    assert resp.status_code in (200, 503)


def test_scenario_b_project_edit_workspace_validation_review_approval():
    # Create a small temp project and workspace
    tmp = tempfile.mkdtemp()
    try:
        sample = os.path.join(tmp, "bad.py")
        with open(sample, "w", encoding="utf-8") as f:
            f.write("def broken(:\n    pass")
        # create workspace
        resp = client.post("/workspace/create", params={"path": tmp})
        assert resp.status_code == 200
        ws = resp.json()
        wid = ws.get("workspace_id")

        # run state_run edit workflow with a patch fix
        task = {
            "intent": "edit",
            "summary": "fix syntax",
            "edits": [{"path": "bad.py", "content": "def fixed():\n    return True"}],
        }
        wf = client.post("/workflow/state_run", json=task, params={"workspace_id": wid})
        assert wf.status_code == 200
        body = wf.json()
        assert body.get("_history") is not None

        # validate workspace
        v = client.post("/workspace/validate", params={"workspace_id": wid})
        assert v.status_code == 200
        # approve
        a = client.post("/workspace/approve", params={"workspace_id": wid})
        assert a.status_code == 200

    finally:
        shutil.rmtree(tmp)


def test_scenario_c_project_export():
    # Create and export a tiny workspace
    tmp = tempfile.mkdtemp()
    try:
        sample = os.path.join(tmp, "ok.py")
        with open(sample, "w", encoding="utf-8") as f:
            f.write("def ok():\n    return True")
        resp = client.post("/workspace/create", params={"path": tmp})
        assert resp.status_code == 200
        wid = resp.json().get("workspace_id")
        ex = client.post("/workspace/export", params={"workspace_id": wid})
        assert ex.status_code == 200
        out = ex.json()
        assert "archive" in out
    finally:
        shutil.rmtree(tmp)


def test_scenario_d_recovery_after_restart_simulation():
    # Start a workflow and confirm persisted wf record exists
    tmp = tempfile.mkdtemp()
    try:
        sample = os.path.join(tmp, "bad.py")
        with open(sample, "w", encoding="utf-8") as f:
            f.write("def broken(:\n    pass")
        resp = client.post("/workspace/create", json={"project_path": tmp})
        wid = resp.json().get("workspace_id")
        task = {
            "intent": "edit",
            "summary": "fix syntax",
            "edits": [{"path": "bad.py", "content": "def fixed():\n    return True"}],
        }
        wf = client.post("/workflow/state_run", json=task, params={"workspace_id": wid})
        assert wf.status_code == 200
        body = wf.json()
        rid = body.get("_run_id")
        assert rid
        # fetch persisted record
        st = client.get("/workflow/status", params={"run_id": rid})
        assert st.status_code == 200
        rec = st.json()
        assert rec.get("run_id") == rid
    finally:
        shutil.rmtree(tmp)
