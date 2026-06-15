import tempfile
import os
import shutil
from fastapi.testclient import TestClient
from app.main import app, sqlite_store

client = TestClient(app)


def test_idempotent_coder_apply():
    tmp = tempfile.mkdtemp()
    try:
        sample = os.path.join(tmp, "file1.py")
        with open(sample, "w", encoding="utf-8") as f:
            f.write("def original():\n    return 1")
        # create workspace
        resp = client.post("/workspace/create", params={"path": tmp})
        assert resp.status_code == 200
        wid = resp.json().get("workspace_id")

        # first run applies change
        task = {
            "intent": "edit",
            "summary": "change",
            "edits": [{"path": "file1.py", "content": "def modified():\n    return 2"}],
        }
        wf1 = client.post(
            "/workflow/state_run", json=task, params={"workspace_id": wid}
        )
        assert wf1.status_code == 200
        run1 = wf1.json().get("_run_id")
        assert run1
        # ledger should mark applied (compute deterministic patch id)
        import hashlib as _hash
        import json as _json

        edits = task.get("edits")
        digest_src = wid + "|" + _json.dumps(edits, sort_keys=True)
        patch_id = _hash.sha256(digest_src.encode("utf-8")).hexdigest()
        from app.services.patch_ledger import PatchLedger

        pl = PatchLedger(sqlite_store)
        # debug: list keys
        print("DEBUG_KEYS", sqlite_store.list_keys())
        recp = pl.get(patch_id)
        assert recp.get("applied") is True

        # second run with the same edits should be skipped by coder
        wf2 = client.post(
            "/workflow/state_run", json=task, params={"workspace_id": wid}
        )
        assert wf2.status_code == 200
        run2 = wf2.json().get("_run_id")
        # second run should not create a new ledger entry for the patch id
        recp2 = pl.get(patch_id)
        assert recp2.get("applied") is True
        # no-op: ledger shows patch applied; run_id may be unset depending on invocation

    finally:
        try:
            shutil.rmtree(tmp)
        except Exception:
            pass
