import sys
import os
import json
import traceback
import tempfile
import shutil
from pathlib import Path

out = {"ok": True, "details": {}}
try:
    backend_dir = Path(__file__).resolve().parents[2] / "backend"
    if str(backend_dir) not in sys.path:
        sys.path.insert(0, str(backend_dir))
    import importlib

    main = importlib.import_module("app.main")
    app = main.app
    out["details"]["app_title"] = getattr(app, "title", None)
    routes = []
    for r in app.routes:
        routes.append(
            {
                "path": getattr(r, "path", None),
                "methods": list(getattr(r, "methods", [])),
                "name": getattr(r, "name", None),
            }
        )
    out["details"]["routes_count"] = len(routes)
    out["details"]["routes_sample"] = routes[:40]
    # Test health endpoint via TestClient
    from fastapi.testclient import TestClient

    client = TestClient(app)
    health_resp = client.get("/health")
    out["details"]["health_status_code"] = health_resp.status_code
    try:
        out["details"]["health_body"] = health_resp.json()
    except Exception:
        out["details"]["health_body"] = str(health_resp.text)
    # services
    svc_names = [
        "workspace_manager",
        "model_factory",
        "provider_router",
        "sqlite_store",
        "memory_manager",
        "memory_v2",
        "observability",
        "indexer",
        "retriever",
        "embedding_adapter",
    ]
    svcs = {}
    for n in svc_names:
        svcs[n] = getattr(main, n, None) is not None
    out["details"]["services_present"] = svcs
    # WorkspaceManager test (create small temp project) - use isolated temp data dir
    try:
        from app.services.workspace_manager import WorkspaceManager

        tmp_wm_data = tempfile.mkdtemp(prefix="verify_wm_data_")
        wm = WorkspaceManager(tmp_wm_data)
        tmp_proj = tempfile.mkdtemp(prefix="tinyproj_")
        with open(os.path.join(tmp_proj, "hello.txt"), "w", encoding="utf-8") as f:
            f.write("hello world")
        meta = wm.create_workspace(tmp_proj)
        out["details"]["workspace_create"] = meta
        ws_id = meta.get("workspace_id")
        snap = wm.snapshot(ws_id)
        out["details"]["workspace_snapshot"] = snap
        snaps = wm.list_snapshots(ws_id)
        out["details"]["workspace_snapshots"] = snaps
        if snaps:
            wm.rollback(ws_id, snaps[0])
            out["details"]["workspace_rollback"] = {"ok": True, "snapshot": snaps[0]}
        res_apply = wm.apply_workspace(ws_id, force=True)
        out["details"]["workspace_apply"] = res_apply
        shutil.rmtree(tmp_proj)
        # cleanup temp workspace data
        try:
            shutil.rmtree(tmp_wm_data)
        except Exception:
            pass
    except Exception:
        out["details"]["workspace_error"] = traceback.format_exc()
    # Project scanner and summarizer on repo root
    try:
        from app.services.project_scanner import ProjectScanner
        from app.services.summarizer import ProjectSummarizer

        idx_path = os.path.join(main.DATA_DIR, "indexes", "verify_index.json")
        ps = ProjectScanner(str(Path.cwd()), idx_path)
        changed = ps.scan()
        out["details"]["project_scan_changed_count"] = len(changed)
        psum = ProjectSummarizer(str(Path.cwd()))
        summ = psum.summarize()
        out["details"]["project_summary"] = {
            "files": summ.get("files"),
            "functions": summ.get("functions"),
            "classes": summ.get("classes"),
        }
    except Exception:
        out["details"]["project_understanding_error"] = traceback.format_exc()
    # Quick scan via endpoint (avoid full re-indexing to keep verification fast)
    try:
        resp = client.post("/projects/scan", params={"path": str(Path.cwd())})
        out["details"]["projects_scan_status"] = resp.status_code
        out["details"]["projects_scan_body"] = resp.json()
    except Exception:
        out["details"]["indexing_error"] = traceback.format_exc()
    # Retrieval tests
    try:
        retrievals = {}
        for mode in ["hybrid", "keyword", "symbol", "path", "semantic"]:
            try:
                r = client.get(
                    "/retrieve", params={"q": "def", "mode": mode, "top_k": 5}
                )
                retrievals[mode] = {"status": r.status_code, "body": r.json()}
            except Exception as e:
                retrievals[mode] = {"error": str(e)}
        out["details"]["retrieval"] = retrievals
    except Exception:
        out["details"]["retrieval_error"] = traceback.format_exc()
    # Memory tests
    try:
        mem_add = client.post(
            "/memory/add",
            params={
                "id": "test-m1",
                "kind": "conversation",
                "data": json.dumps({"msg": "hello"}),
            },
        )
        out["details"]["memory_add_status"] = mem_add.status_code
        mem_q = client.get("/memory/query", params={"kind": "conversation"})
        out["details"]["memory_query"] = mem_q.json()
    except Exception:
        out["details"]["memory_error"] = traceback.format_exc()
    # Agent execute
    try:
        ae = client.post(
            "/agent/execute", json={"intent": "diagnose", "summary": "run health"}
        )
        out["details"]["agent_execute_status"] = ae.status_code
        out["details"]["agent_execute_body"] = ae.json()
    except Exception:
        out["details"]["agent_error"] = traceback.format_exc()
    # Workflow state run
    try:
        wf = client.post(
            "/workflow/state_run", json={"intent": "edit", "summary": "noop"}
        )
        out["details"]["workflow_state_run_status"] = wf.status_code
        out["details"]["workflow_state_run_body"] = wf.json()
    except Exception:
        out["details"]["workflow_error"] = traceback.format_exc()
    # Validation pipeline with broken sample
    try:
        broken_dir = tempfile.mkdtemp(prefix="brokenproj_")
        badfile = os.path.join(broken_dir, "bad.py")
        with open(badfile, "w", encoding="utf-8") as f:
            f.write("def broken(:\n    pass")
        # run workflow without indexing
        wf2 = client.post(
            "/workflow/state_run",
            json={
                "intent": "edit",
                "summary": "fix syntax",
                "edits": [
                    {"path": "bad.py", "content": "def fixed():\n    return True"}
                ],
            },
        )
        out["details"]["validation_pipeline"] = {
            "status": wf2.status_code,
            "body": wf2.json(),
        }
        shutil.rmtree(broken_dir)
    except Exception:
        out["details"]["validation_pipeline_error"] = traceback.format_exc()
    # Diagnostics
    try:
        d = client.get("/diagnostics")
        out["details"]["diagnostics"] = d.json()
    except Exception:
        out["details"]["diagnostics_error"] = traceback.format_exc()
    # Export
    try:
        wlist = client.get("/workspaces").json()
        if wlist.get("workspaces"):
            wid = wlist["workspaces"][0]["id"]
            ex = client.post("/workspace/export", params={"workspace_id": wid})
            out["details"]["export"] = {"status": ex.status_code, "body": ex.json()}
        else:
            out["details"]["export"] = {"ok": False, "reason": "no workspace"}
    except Exception:
        out["details"]["export_error"] = traceback.format_exc()
except Exception:
    out["ok"] = False
    out["error"] = traceback.format_exc()

print(json.dumps(out, indent=2))
