import tempfile
import os
import shutil
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_metrics_agents_recorded():
    tmp = tempfile.mkdtemp()
    try:
        sample = os.path.join(tmp, "bad.py")
        with open(sample, "w", encoding="utf-8") as f:
            f.write("def broken(:\n    pass")
        # create workspace
        resp = client.post("/workspace/create", params={"path": tmp})
        assert resp.status_code == 200
        wid = resp.json().get("workspace_id")

        # run state_run edit workflow with a patch fix
        task = {
            "intent": "edit",
            "summary": "fix syntax",
            "edits": [{"path": "bad.py", "content": "def fixed():\n    return True"}],
        }
        wf = client.post("/workflow/state_run", json=task, params={"workspace_id": wid})
        assert wf.status_code == 200

        # now query metrics
        m = client.get("/metrics/agents")
        assert m.status_code == 200
        body = m.json()
        assert body.get("ok") is True
        agents = body.get("agents", [])
        names = {a.get("agent") for a in agents}
        # expect supervisor, coder, validator, reviewer to be present
        for expected in ("supervisor", "coder", "validator", "reviewer"):
            assert expected in names
    finally:
        try:
            shutil.rmtree(tmp)
        except Exception:
            pass
