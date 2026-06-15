import sys
import os
import json
import tempfile
import shutil
from pathlib import Path

backend_dir = Path(__file__).resolve().parents[2] / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))
from app.main import settings, memory_manager, observability, provider_router
from app.agents.supervisor import SupervisorAgent

# create small workspace
proj = tempfile.mkdtemp(prefix="agentproj_")
bad = os.path.join(proj, "bad.py")
with open(bad, "w", encoding="utf-8") as f:
    f.write("def broken(:\n    pass")
tools = {
    "workspace_root": proj,
    "memory": memory_manager,
    "observability": observability,
    "provider_router": provider_router,
}
agent = SupervisorAgent(settings, tools)
# prepare edit task
task = {
    "intent": "edit",
    "summary": "fix syntax",
    "edits": [{"path": "bad.py", "content": "def fixed():\n    return True"}],
}
res = agent.handle_task(task)
print(json.dumps(res, indent=2))
# cleanup
shutil.rmtree(proj)
