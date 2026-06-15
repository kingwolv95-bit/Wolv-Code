import tempfile
import os
from fastapi.testclient import TestClient
from app.main import app, workflow_locks

client = TestClient(app)


def test_workflow_resume_and_lock():
    # create a workspace
    tmp = tempfile.mkdtemp()
    try:
        with open(os.path.join(tmp, "bad.py"), "w", encoding="utf-8") as f:
            f.write("def broken(:\n    pass")
        resp = client.post("/workspace/create", params={"path": tmp})
        assert resp.status_code == 200
        wid = resp.json().get("workspace_id")
        # start a workflow state_run
        wf = client.post(
            "/workflow/state_run",
            json={
                "intent": "edit",
                "summary": "fix syntax",
                "edits": [
                    {"path": "bad.py", "content": "def fixed():\n    return True"}
                ],
            },
            params={"workspace_id": wid},
        )
        assert wf.status_code == 200
        run_id = wf.json().get("_run_id")
        assert run_id
        # Acquire lock manually to simulate concurrent resume attempt
        ok = workflow_locks.acquire(run_id, "tester", ttl=10)
        assert ok is True
        # second resume should be rejected due to lock
        r2 = client.post("/workflow/resume", params={"run_id": run_id})
        assert r2.status_code == 409
        # release and resume should succeed
        workflow_locks.release(run_id, "tester")
        r3 = client.post("/workflow/resume", params={"run_id": run_id})
        assert r3.status_code == 200
    finally:
        try:
            import shutil

            shutil.rmtree(tmp)
        except Exception:
            pass
