import os
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_diagnostics_unified_and_export():
    r = client.get("/diagnostics/unified")
    assert r.status_code == 200
    # generate docs
    g = client.post("/export/generate_docs")
    assert g.status_code == 200
    body = g.json()
    exp = body.get("exported_to")
    assert exp and os.path.exists(exp)
    # snapshot export should error for missing workspace
    se = client.post(
        "/export/snapshot", params={"workspace_id": "nope", "snapshot_name": "s1"}
    )
    assert se.status_code == 404
