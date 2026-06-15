import sys
import os
from pathlib import Path

backend_dir = Path(__file__).resolve().parents[2] / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))
from app.main import workspace_manager
from app.services.workspace_manager import WorkspaceManager
import tempfile
import shutil

# use isolated temp data dir for workspace manager to avoid polluting real data
tmp_wm_data = tempfile.mkdtemp(prefix="verify_wm_data_")
workspace_manager = WorkspaceManager(tmp_wm_data)
import tempfile
import shutil

# create tiny project
tmp = tempfile.mkdtemp(prefix="tinyproj_")
with open(os.path.join(tmp, "a.txt"), "w", encoding="utf-8") as f:
    f.write("hello")
meta = workspace_manager.create_workspace(tmp)
print("created:", meta)
wsid = meta.get("workspace_id")
print("snapshot:", workspace_manager.snapshot(wsid))
print("snapshots:", workspace_manager.list_snapshots(wsid))
# apply (force)
print("apply:", workspace_manager.apply_workspace(wsid, force=True))
# rollback if snapshots exist
snaps = workspace_manager.list_snapshots(wsid)
if snaps:
    print("rollback:", workspace_manager.rollback(wsid, snaps[0]))
# show metadata file
p = os.path.join(workspace_manager.workspaces_dir, wsid, "workspace.json")
print("meta file:", p)
print(open(p, "r", encoding="utf-8").read())
# cleanup
shutil.rmtree(tmp)
# cleanup workspace manager data
try:
    shutil.rmtree(tmp_wm_data)
except Exception:
    pass
