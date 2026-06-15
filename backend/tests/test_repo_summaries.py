import tempfile
import os
import shutil
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_repo_summaries():
    tmp = tempfile.mkdtemp()
    try:
        a = os.path.join(tmp, "a.py")
        with open(a, "w", encoding="utf-8") as f:
            f.write("def foo():\n    return 1\n\nclass C:\n    pass\n")
        r = client.get("/repo/summaries", params={"path": tmp})
        assert r.status_code == 200
        j = r.json()
        assert "functions" in j and "classes" in j and "modules" in j
    finally:
        shutil.rmtree(tmp)
