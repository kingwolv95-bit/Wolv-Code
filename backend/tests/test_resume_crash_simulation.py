import tempfile
import os
import json
import shutil
from fastapi.testclient import TestClient
from app.main import app, sqlite_store, workflow_locks

client = TestClient(app)


def test_resume_after_simulated_crash_and_lock():
    tmp = tempfile.mkdtemp()
    try:
        sample = os.path.join(tmp, "bad.py")
        with open(sample, "w", encoding="utf-8") as f:
            f.write("def broken(:\n    pass")
        # create workspace
        resp = client.post("/workspace/create", params={"path": tmp})
        assert resp.status_code == 200
        wid = resp.json().get("workspace_id")

        # start workflow
        task = {
            "intent": "edit",
            "summary": "fix syntax",
            "edits": [{"path": "bad.py", "content": "def fixed():\n    return True"}],
        }
        wf = client.post("/workflow/state_run", json=task, params={"workspace_id": wid})
        assert wf.status_code == 200
        run_id = wf.json().get("_run_id")
        assert run_id

        # fetch persisted record and simulate crash by truncating history to validator
        raw = sqlite_store.get(f"wf:{run_id}")
        assert raw
        rec = json.loads(raw)
        hist = rec.get("history", [])
        # keep only up to validator if present
        truncated = []
        for h in hist:
            truncated.append(h)
            if h.get("state") == "validator":
                break
        rec["history"] = truncated
        rec["current_state"] = "validator"
        rec["status"] = "running"
        if "completed_at" in rec:
            del rec["completed_at"]
        sqlite_store.set(f"wf:{run_id}", json.dumps(rec))

        # hold lock to simulate concurrent resume attempt
        ok = workflow_locks.acquire(run_id, "tester", ttl=10)
        assert ok is True
        r_locked = client.post("/workflow/resume", params={"run_id": run_id})
        assert r_locked.status_code == 409
        workflow_locks.release(run_id, "tester")

        # now resume should succeed
        r = client.post("/workflow/resume", params={"run_id": run_id})
        assert r.status_code == 200
        # verify persisted run now completed and includes reviewer
        final_raw = sqlite_store.get(f"wf:{run_id}")
        assert final_raw
        final = json.loads(final_raw)
        assert final.get("status") in ("completed", "pending_approval")
    finally:
        try:
            shutil.rmtree(tmp)
        except Exception:
            pass
