import os
import shutil
import tempfile

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_artifact_generation_and_listing():
    tmp = tempfile.mkdtemp()
    try:
        sample = os.path.join(tmp, "ok.py")
        with open(sample, "w", encoding="utf-8") as f:
            f.write("def ok():\n    return True\n")

        ws = client.post("/workspace/create", params={"path": tmp})
        assert ws.status_code == 200
        workspace_id = ws.json().get("workspace_id")

        approve = client.post("/workspace/approve", params={"workspace_id": workspace_id})
        assert approve.status_code == 200

        artifact = client.post("/artifacts/generate", params={"workspace_id": workspace_id, "kind": "export"})
        assert artifact.status_code == 200
        body = artifact.json()
        assert body.get("artifact_id")
        assert os.path.exists(body.get("archive_path"))

        listed = client.get("/artifacts")
        assert listed.status_code == 200
        items = listed.json().get("artifacts", [])
        assert any(item.get("artifact_id") == body.get("artifact_id") for item in items)
    finally:
        shutil.rmtree(tmp)
