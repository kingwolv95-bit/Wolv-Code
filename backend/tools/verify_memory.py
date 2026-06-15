import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parents[2] / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))
from app.main import memory_v2
import uuid

mid = str(uuid.uuid4())
memory_v2.add_memory(mid, "conversation", {"msg": "hello from verify_memory"})
print("added", mid)
res = memory_v2.query_memories(kind="conversation")
print("query count", len(res))
print(res[:3])
