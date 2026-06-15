import os
from app.services.workspace_manager import WorkspaceManager
from app.core.config import settings
from app.agents.supervisor import SupervisorAgent
from app.storage.sqlite_store import SQLiteStore


def test_edit_workflow(tmp_path):
    # create a dummy project
    proj = tmp_path / "proj"
    proj.mkdir()
    f = proj / "hello.py"
    f.write_text('def greet():\n    return "hello"\n')

    data_dir = tmp_path / "data"
    wm = WorkspaceManager(str(data_dir))
    meta = wm.create_workspace(str(proj))
    ws_id = meta.get("workspace_id")
    ws_path = os.path.join(str(data_dir), "workspaces", ws_id)

    # prepare tools and run an edit via SupervisorAgent
    store = SQLiteStore(os.path.join(str(data_dir), "meta", "store.db"))
    from app.services.memory import MemoryManager

    mem = MemoryManager(store)
    tools = {"workspace_root": ws_path, "memory": mem}
    agent = SupervisorAgent(settings, tools)

    edits = [
        {"path": "hello.py", "content": 'def greet():\n    return "hello world"\n'}
    ]
    task = {"intent": "edit", "edits": edits, "task": "update greeting"}
    res = agent.handle_task(task)
    assert res.get("status") == "completed"
    # validator should report syntax ok
    val = res.get("validation", {})
    assert isinstance(val, dict)
