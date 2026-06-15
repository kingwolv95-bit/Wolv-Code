import os
import json
import tempfile
import shutil

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "backend", "data")
WS_DIR = os.path.join(DATA_DIR, "workspaces")

if __name__ == "__main__":
    removed = []
    if not os.path.exists(WS_DIR):
        print("no workspaces dir found")
        raise SystemExit(1)
    for wid in os.listdir(WS_DIR):
        wpath = os.path.join(WS_DIR, wid)
        meta = os.path.join(wpath, "workspace.json")
        if not os.path.exists(meta):
            continue
        try:
            j = json.loads(open(meta, "r", encoding="utf-8").read())
        except Exception:
            continue
        src = j.get("project_path")
        try:
            if src and os.path.commonpath([src, tempfile.gettempdir()]) == tempfile.gettempdir():
                print(f"Removing ephemeral workspace: {wid} (source: {src})")
                shutil.rmtree(wpath)
                removed.append(wid)
        except Exception:
            continue
    print(f"Removed {len(removed)} workspaces")
