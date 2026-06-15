import tempfile
import os
import shutil
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_kg_relations_basic():
    tmp = tempfile.mkdtemp()
    try:
        a = os.path.join(tmp, "a.py")
        b = os.path.join(tmp, "b.py")
        with open(a, "w", encoding="utf-8") as f:
            f.write("from b import g\ndef f():\n    return g()\n")
        with open(b, "w", encoding="utf-8") as f:
            f.write("def g():\n    return 1\n")
        # build graph
        r = client.post("/graph/build", params={"path": tmp})
        assert r.status_code == 200
        # query for symbol g
        q = client.get("/kg/query", params={"path": tmp, "q": "g"})
        assert q.status_code == 200
        res = q.json().get("results")
        assert isinstance(res, list)
        # relations for repo
        rel = client.get("/kg/relations", params={"path": tmp, "kind": "repo"})
        assert rel.status_code == 200
        j = rel.json()
        assert "node_count" in j and "edge_count" in j
    finally:
        shutil.rmtree(tmp)
