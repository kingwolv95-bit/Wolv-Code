from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_memory_add_get_query_summary():
    data = {"user": "alice", "text": "This is a conversation turn about X."}
    r = client.post("/memory/add", params={"kind": "conversation"}, json=data)
    assert r.status_code == 200
    mem = r.json().get("memory")
    assert mem and mem.get("id")
    mid = mem.get("id")
    g = client.get("/memory/get", params={"id": mid})
    assert g.status_code == 200
    q = client.get(
        "/memory/query", params={"kind": "conversation", "q": "conversation"}
    )
    assert q.status_code == 200
    s = client.get("/memory/summary", params={"kind": "conversation"})
    assert s.status_code == 200
