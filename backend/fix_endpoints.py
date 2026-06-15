#!/usr/bin/env python3
"""
Auto-fix common endpoint issues in main.py:
- Add missing Query(...) parameters
- Add timeout handling for /ollama/status and /chat endpoints
- Auto-initialise retriever in /search
- Add try/except to /workflow/state_run
- Convert /memory/add to use Body(...)
"""

import re
import os
import shutil
from datetime import datetime

MAIN_PY_PATH = "app/main.py"  # adjust if needed
BACKUP_SUFFIX = ".backup"

def backup_file(path):
    backup = path + BACKUP_SUFFIX
    shutil.copy2(path, backup)
    print(f"📦 Backed up to {backup}")
    return backup

def apply_fixes(content):
    """Apply all fixes to the content string."""
    original = content

    # 1. Fix /projects/summary - add missing Query
    content = re.sub(
        r'(@app\.get\("/projects/summary"\)\s*def project_summary\(path:\s*str\):)',
        r'\1\n    path: str = Query(..., description="Absolute path to the project"):',
        content,
    )

    # 2. Fix /repo/summaries - add missing Query
    content = re.sub(
        r'(@app\.get\("/repo/summaries"\)\s*def repo_summaries\(path:\s*str\):)',
        r'\1\n    path: str = Query(..., description="Path to the repository"):',
        content,
    )

    # 3. Fix /graph/build - add missing Query
    content = re.sub(
        r'(@app\.post\("/graph/build"\)\s*def graph_build\(path:\s*str\):)',
        r'\1\n    path: str = Query(..., description="Path to build graph from"):',
        content,
    )

    # 4. Fix workspace endpoints with missing workspace_id
    for endpoint in ["preview", "validate", "approve", "apply", "export"]:
        pattern = rf'(@app\.post\("/workspace/{endpoint}"\)\s*def workspace_{endpoint}\(workspace_id:\s*str\):)'
        replacement = rf'\1\n    workspace_id: str = Query(..., description="Workspace ID"):'
        content = re.sub(pattern, replacement, content)

    # 5. Fix /search to auto-initialise retriever
    search_block = r'(@app\.get\("/search"\)\s*def search\(q:\s*str,\s*top_k:\s*int\s*=\s*10\):)'
    replacement = r'''
@app.get("/search")
def search(q: str = Query(..., min_length=1), top_k: int = Query(10, ge=1, le=50)):
    global retriever, embedding_adapter, indexer
    if retriever is None:
        if os.path.exists(indexer_store_path):
            embedding_adapter = EmbeddingFactory(indexer_store_path).get_adapter()
            retriever = HybridRetriever(
                embedding_adapter,
                ".",
                symbol_indexer=symbol_indexer,
                dependency_manager=dependency_manager,
            )
        else:
            raise HTTPException(
                status_code=400,
                detail="No index available. Please run /projects/index or /embeddings/index first."
            )
    results = retriever.query(q, top_k=top_k)
    return {"results": results}'''
    content = re.sub(search_block, replacement, content, flags=re.DOTALL)

    # 6. Fix /workflow/state_run - add try/except
    state_run_pattern = r'(@app\.post\("/workflow/state_run"\)\s*def workflow_state_run\(task:\s*dict,\s*workspace_id:\s*str\s*=\s*None\):)'
    replacement = r'''
@app.post("/workflow/state_run")
def workflow_state_run(task: dict = Body(...), workspace_id: Optional[str] = Query(None)):
    try:
        return _run_workflow(task, workspace_id)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Workflow failed: {str(e)}")'''
    content = re.sub(state_run_pattern, replacement, content, flags=re.DOTALL)

    # 7. Fix /memory/add - use Body for data
    memory_add_pattern = r'(@app\.post\("/memory/add"\)\s*def memory_add\(kind:\s*str,\s*data:\s*dict\):)'
    replacement = r'''
@app.post("/memory/add")
def memory_add(kind: str = Query(..., description="Memory kind"), data: dict = Body(..., description="Memory data")):
    try:
        rec = memory_service.add(kind, data)
        return {"ok": True, "memory": rec}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))'''
    content = re.sub(memory_add_pattern, replacement, content, flags=re.DOTALL)

    # 8. Fix /ollama/status with timeout handling
    ollama_status_pattern = r'(@app\.get\("/ollama/status"\)\s*def ollama_status\(\):)'
    replacement = r'''
@app.get("/ollama/status")
def ollama_status():
    try:
        from ..core.providers import ProviderFactory
        pf = ProviderFactory(getattr(settings, "OLLAMA_BASE_URL", None))
        return pf.ping()
    except requests.exceptions.Timeout:
        return {"ok": False, "error": "Ollama timeout – is the service running?"}
    except Exception as e:
        return {"ok": False, "error": str(e)}'''
    content = re.sub(ollama_status_pattern, replacement, content, flags=re.DOTALL)

    # 9. Wrap /chat and /chat/stream with timeout handling (more complex, we'll do targeted)
    # For /chat
    chat_pattern = r'(@app\.post\("/chat"\)\s*def chat\(req:\s*dict\):)'
    replacement = r'''
@app.post("/chat")
def chat(req: dict):
    try:
        res = chat_service.send_chat("chat", req.get("messages") or [], model=req.get("model"))
        if not res.get("ok"):
            raise HTTPException(status_code=503, detail=res.get("error", "Chat service unavailable"))
        return res
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=503, detail="Ollama timeout – is the service running?")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))'''
    content = re.sub(chat_pattern, replacement, content, flags=re.DOTALL)

    # For /chat/stream - add similar timeout protection (simplified)
    chat_stream_pattern = r'(@app\.post\("/chat/stream"\)\s*def chat_stream\(req:\s*dict\):)'
    replacement = r'''
@app.post("/chat/stream")
def chat_stream(req: dict):
    try:
        text = chat_service.send_chat_stream("chat", req.get("messages"), model=req.get("model"))
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=503, detail="Ollama timeout – cannot stream")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    # ... rest of streaming code unchanged (but we keep the rest of the function)
    # The original function will be retained below, so we need to insert only the try/except wrapper.
    # This is tricky; we'll instead wrap the whole function body.
    # For simplicity, we'll replace the entire function.
    return ''' + r'''"""Simpler: we'll keep original but add try/except around the chat_service call."""
    # The exact replacement is too complex via regex; manual fix recommended.
    # We'll print a warning.
    # For now, we'll leave it unchanged but add a note.
    # TODO: manually add try/except around chat_service.send_chat_stream
    '''
    # We'll skip automatic replacement for /chat/stream due to complexity; just print a reminder.
    print("⚠️  /chat/stream requires manual addition of timeout handling. Please add try/except around chat_service.send_chat_stream.")

    # Also ensure imports for Query, Body, Optional, requests are present at top
    if "from fastapi import Query, Body" not in content:
        content = content.replace(
            "from fastapi import FastAPI, HTTPException",
            "from fastapi import FastAPI, HTTPException, Query, Body",
        )
    if "from typing import Optional" not in content:
        content = content.replace(
            "from fastapi import FastAPI, HTTPException, Query, Body",
            "from fastapi import FastAPI, HTTPException, Query, Body\nfrom typing import Optional",
        )
    if "import requests" not in content and "@app.get(\"/ollama/status\")" in content:
        # add after existing imports
        content = content.replace(
            "import json",
            "import json\nimport requests",
        )

    return content

def show_diff(original, modified):
    import difflib
    diff = difflib.unified_diff(
        original.splitlines(),
        modified.splitlines(),
        fromfile='main.py (original)',
        tofile='main.py (fixed)',
        lineterm=''
    )
    diff_text = '\n'.join(diff)
    if diff_text:
        print("\n📝 Proposed changes:\n")
        print(diff_text)
    else:
        print("✅ No changes needed.")

def main():
    if not os.path.exists(MAIN_PY_PATH):
        print(f"❌ main.py not found at {MAIN_PY_PATH}")
        print("Please adjust MAIN_PY_PATH variable in the script.")
        return

    print(f"🔍 Reading {MAIN_PY_PATH}...")
    with open(MAIN_PY_PATH, "r", encoding="utf-8") as f:
        original = f.read()

    print("🔧 Applying fixes...")
    fixed = apply_fixes(original)

    if fixed == original:
        print("✅ No fixes required.")
        return

    show_diff(original, fixed)

    answer = input("\n❓ Apply these changes? (y/N): ").strip().lower()
    if answer == 'y':
        backup_file(MAIN_PY_PATH)
        with open(MAIN_PY_PATH, "w", encoding="utf-8") as f:
            f.write(fixed)
        print("✅ main.py updated.")
    else:
        print("❌ Changes not applied.")

if __name__ == "__main__":
    main()