from app.services.version_manager import VersionManager
from app.main import sqlite_store
import uuid


def test_version_manager_record_and_list():
    vm = VersionManager(sqlite_store)
    run_id = str(uuid.uuid4())
    workspace_id = "ws-test"
    snapshot = "snapshot-123"
    rec = vm.record(
        run_id, workspace_id, snapshot, patch_id="p-1", metadata={"note": "test"}
    )
    assert rec["run_id"] == run_id
    g = vm.get(run_id)
    assert g.get("snapshot") == snapshot
    lst = vm.list_for_workspace(workspace_id)
    assert any(r.get("run_id") == run_id for r in lst)
