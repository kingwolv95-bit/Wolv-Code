import os
from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from typing import Optional
import requests

try:
    from .services.chat_service import ChatService
except Exception:
    ChatService = None
from .services.project_scanner import ProjectScanner
from .services.summarizer import ProjectSummarizer
from .services.workspace_manager import WorkspaceManager
from .agents.supervisor import SupervisorAgent
from .services.indexer import Indexer
from .tools.retrieval import HybridRetriever
from .core.embedding_factory import EmbeddingFactory
from .tools.diff_tool import diff_directories
from .services.exporter import Exporter
from .services.graph_service import GraphService
from .services.artifact_service import ArtifactService

try:
    from .storage.sqlite_store import SQLiteStore
except Exception:

    class SQLiteStore:
        def __init__(self, path: str = None):
            self._d = {}
            self._logs = []

        def set(self, key: str, value: str):
            self._d[key] = value

        def get(self, key: str):
            return self._d.get(key)

        def list_keys(self, prefix: str = None):
            if prefix:
                return [k for k in self._d.keys() if k.startswith(prefix)]
            return list(self._d.keys())

        def add_log(self, id: str, ts: float, level: str, payload: str):
            self._logs.append((id, ts, level, payload))

        def list_logs(self, limit: int = 100):
            return list(reversed(self._logs))[:limit]


import json
from .services.langgraph_workflow import Workflow
import time
import uuid
from .services.memory import MemoryManager
from .services.memory_v2 import MemoryV2
from .services.observability import Observability
from .services.memory_service import MemoryService
from .services.repo_summaries import RepoSummaries
from .core.provider_router import ProviderRouter
from .services.compression_cache import CompressionCache

app = FastAPI()
from .api.artifacts import router as artifacts_router
app.include_router(artifacts_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
from .services.agent_metrics import AgentMetricsStore
from .services.workflow_lock import WorkflowLockManager

# initialize data dirs and stores
DATA_DIR = os.path.abspath(os.path.join(os.getcwd(), "data"))
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(os.path.join(DATA_DIR, "meta"), exist_ok=True)
os.makedirs(os.path.join(DATA_DIR, "indexes"), exist_ok=True)

# sqlite-backed kv store
sqlite_store = SQLiteStore(os.path.join(DATA_DIR, "meta", "store.db"))

# managers / services
memory_manager = MemoryManager(sqlite_store)
memory_v2 = MemoryV2(os.path.join(DATA_DIR, "meta", "mem_v2.db"))
memory_service = MemoryService(os.path.join(DATA_DIR, "meta", "mem_v2.db"))
agent_metrics = AgentMetricsStore(sqlite_store)
workflow_locks = WorkflowLockManager(sqlite_store)
from .services.patch_ledger import PatchLedger

patch_ledger = PatchLedger(sqlite_store)
workspace_manager = WorkspaceManager(DATA_DIR)
exporter = Exporter(DATA_DIR)
artifact_service = ArtifactService(DATA_DIR, sqlite_store)
from .services.version_manager import VersionManager

version_manager = VersionManager(sqlite_store)
from .services.index_manager import IndexManager
from .services.symbol_indexer import SymbolIndexer
from .services.dependency_manager import DependencyManager
from .services.context_bundler import ContextBundler

# embedding store imported lazily where needed to avoid heavy deps during test collection
index_manager = IndexManager(
    DATA_DIR,
    os.path.join(DATA_DIR, "meta", "index.json"),
    os.path.join(DATA_DIR, "indexes", "embeddings.json"),
)
symbol_indexer = SymbolIndexer(DATA_DIR, sqlite_store)
dependency_manager = DependencyManager(
    DATA_DIR, os.path.join(DATA_DIR, "graphs", "project.gpickle")
)
context_bundler = ContextBundler(DATA_DIR)

# indexing globals
indexer = None
retriever = None
embedding_adapter = None
indexer_store_path = os.path.join(DATA_DIR, "indexes", "embeddings.json")

observability = Observability(sqlite_store)
provider_router = ProviderRouter(settings)
from .services.provider_health import ProviderHealthManager

provider_health = ProviderHealthManager(sqlite_store)
provider_router.set_health_manager(provider_health)
compression_cache = CompressionCache(sqlite_store, ".")
# chat service instance (may be None if optional deps missing)
chat_service = ChatService() if ChatService is not None else None
# rollback engine
from .services.rollback_engine import RollbackEngine

rollback_engine = RollbackEngine(
    sqlite_store, workspace_manager, validator_agent=None, patch_ledger=patch_ledger
)


@app.get("/health")
def health():
    """Lightweight non-invasive health endpoint for instrumentation and probes.

    Returns a small structured summary about key subsystems without mutating state.
    """
    try:
        out = {
            "ok": True,
            "data_path": DATA_DIR,
            "services": {
                "sqlite_store": sqlite_store is not None,
                "retriever_available": retriever is not None,
                "memory_v2_has_summary": hasattr(memory_v2, "summary"),
                "provider_health_attached": provider_health is not None,
            },
        }
        return out
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/projects/scan")
def projects_scan(path: str = Query(..., description="Path to scan")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    idx_path = os.path.join(DATA_DIR, "indexes", "index.json")
    ps = ProjectScanner(path, idx_path)
    changed = ps.scan()
    # index changed files into embedding store
    global indexer, retriever, embedding_adapter
    if changed:
        if indexer is None:
            # create indexer with current embedding adapter if available
            embedding_adapter = (
                embedding_adapter or EmbeddingFactory(indexer_store_path).get_adapter()
            )
            indexer = Indexer(path, indexer_store_path, embedding_adapter)
        if embedding_adapter is None:
            embedding_adapter = EmbeddingFactory(indexer_store_path).get_adapter()
        indexer.index_files(list(changed.keys()))
        # prefer adapter for semantic retrieval if present
        emb_store = (
            embedding_adapter if embedding_adapter is not None else indexer.store
        )
        retriever = HybridRetriever(
            emb_store,
            path,
            symbol_indexer=symbol_indexer,
            dependency_manager=dependency_manager,
        )
    return {"changed": changed}


@app.post("/projects/index")
def projects_index(path: str = Query(..., description="Path to index")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    # full re-index
    files = []
    for root, _dirs, fns in os.walk(path):
        for fn in fns:
            if fn.endswith((".py", ".js", ".ts", ".md", ".json")):
                files.append(os.path.join(root, fn))
    global indexer, retriever, embedding_adapter
    embedding_adapter = (
        embedding_adapter or EmbeddingFactory(indexer_store_path).get_adapter()
    )
    indexer = Indexer(path, indexer_store_path, embedding_adapter)
    indexer.index_files(files)
    emb_store = embedding_adapter if embedding_adapter is not None else indexer.store
    retriever = HybridRetriever(
        emb_store,
        path,
        symbol_indexer=symbol_indexer,
        dependency_manager=dependency_manager,
    )
    return {"indexed": len(files)}


@app.post("/embeddings/index")
def embeddings_index(path: str = Query(..., description="Path to index")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    files = []
    for root, _dirs, fns in os.walk(path):
        for fn in fns:
            if fn.endswith((".py", ".js", ".ts", ".md", ".json")):
                files.append(os.path.join(root, fn))
    global indexer, embedding_adapter
    embedding_adapter = (
        embedding_adapter or EmbeddingFactory(indexer_store_path).get_adapter()
    )
    indexer = Indexer(path, indexer_store_path, embedding_adapter)
    indexer.index_files(files)
    return {"indexed": len(files)}


@app.get("/embeddings/query")
def embeddings_query(q: str = Query(..., min_length=1), top_k: int = Query(10, ge=1, le=100)):
    global retriever, embedding_adapter
    if retriever:
        res = retriever.query(q, top_k=top_k)
        return {"results": res}
    if embedding_adapter:
        res = embedding_adapter.query(q, top_k=top_k)
        return {"results": res}
    raise HTTPException(
        status_code=400, detail="no index or embedding backend available"
    )


@app.get("/search")
def search(q: str = Query(..., min_length=1), top_k: int = Query(10, ge=1, le=50)):
    global retriever, embedding_adapter, indexer
    if retriever is None:
        # Try to initialize from existing embeddings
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
    res = retriever.query(q, top_k=top_k)
    return {"results": res}


@app.post("/workspace/preview")
def workspace_preview(workspace_id: str = Query(..., description="Workspace ID")):
    ws_path = os.path.join(DATA_DIR, "workspaces", workspace_id)
    meta_path = os.path.join(ws_path, "workspace.json")
    if not os.path.exists(meta_path):
        raise HTTPException(status_code=404, detail="workspace not found")
    meta = json.loads(open(meta_path, "r", encoding="utf-8").read())
    project_path = meta.get("project_path")
    diffs = diff_directories(project_path, ws_path)
    # Return diffs as text
    out = {p: "".join(d) for p, d in diffs}
    return {"diffs": out}


@app.post("/memory/add")
def memory_add(kind: str = Query(..., description="Memory kind"), data: dict = Body(..., description="Memory data")):
    try:
        rec = memory_service.add(kind, data)
        return {"ok": True, "memory": rec}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/workflow/stream_run")
def workflow_stream_run(task: dict = Body(...), workspace_id: Optional[str] = Query(None)):
    """Run workflow in background and stream workflow metadata updates via SSE.

    Streams events with keys: run_id, status, current_state, history (last entry),
    model_used, tools_used, context_size, files_accessed, errors.
    """
    from fastapi.responses import StreamingResponse
    import threading

    # create a new run record (similar to /workflow/state_run)
    run_id = str(uuid.uuid4())
    wf_record = {
        "run_id": run_id,
        "task": task,
        "workspace_id": workspace_id,
        "status": "running",
        "current_state": "build_context",
        "history": [],
        "created_at": time.time(),
        "start_time": time.time(),
        "end_time": None,
        "duration": None,
        "model_used": [],
        "tools_used": [],
        "context_size": None,
        "files_accessed": [],
        "validation_results": None,
        "errors": [],
    }
    try:
        sqlite_store.set(f"wf:{run_id}", json.dumps(wf_record))
    except Exception:
        pass

    def run_bg():
        try:
            # call shared runner which will persist intermediate updates to sqlite_store
            _run_workflow(task, workspace_id, run_id=run_id)
        except Exception:
            try:
                sqlite_store.set(f"wf:{run_id}", json.dumps({**wf_record, "status": "failed"}))
            except Exception:
                pass

    # start background thread
    t = threading.Thread(target=run_bg, daemon=True)
    t.start()

    def event_stream():
        last = None
        while True:
            try:
                raw = sqlite_store.get(f"wf:{run_id}")
                if not raw:
                    time.sleep(0.2)
                    continue
                cur = json.loads(raw)
                # send update only if changed
                if cur != last:
                    last = cur
                    # emit selected metadata
                    payload = {
                        "run_id": cur.get("run_id"),
                        "status": cur.get("status"),
                        "current_state": cur.get("current_state"),
                        "history": cur.get("history", [])[-1:] ,
                        "model_used": cur.get("model_used"),
                        "tools_used": cur.get("tools_used"),
                        "context_size": cur.get("context_size"),
                        "files_accessed": cur.get("files_accessed"),
                        "errors": cur.get("errors"),
                    }
                    yield f"data: {json.dumps(payload)}\n\n"
                if cur.get("status") in ("completed", "pending_approval", "failed"):
                    break
            except Exception:
                pass
            time.sleep(0.25)
        # final emission
        try:
            raw = sqlite_store.get(f"wf:{run_id}")
            if raw:
                cur = json.loads(raw)
                yield f"data: {json.dumps({ 'run_id': cur.get('run_id'), 'status': cur.get('status'), 'current_state': cur.get('current_state'), 'history': cur.get('history', []) })}\n\n"
        except Exception:
            pass

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.get("/memory/get")
def memory_get(id: str = Query(..., description="Memory ID")):
    try:
        rec = memory_service.get(id)
        if not rec:
            raise HTTPException(status_code=404, detail="memory not found")
        return {"ok": True, "memory": rec}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/memory/query")
def memory_query(kind: Optional[str] = Query(None), q: Optional[str] = Query(None), limit: int = Query(20, ge=1, le=1000)):
    try:
        res = memory_service.query(kind=kind, q=q, limit=limit)
        return {"ok": True, "results": res}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/memory/summary")
def memory_summary(kind: Optional[str] = Query(None), limit: int = Query(20, ge=1, le=1000)):
    try:
        s = memory_service.summarize(kind=kind, limit=limit)
        return {"ok": True, "summary": s}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/workspace/approve")
def workspace_approve(workspace_id: str = Query(..., description="Workspace ID")):
    ws_path = os.path.join(DATA_DIR, "workspaces", workspace_id)
    meta_path = os.path.join(ws_path, "workspace.json")
    if not os.path.exists(meta_path):
        raise HTTPException(status_code=404, detail="workspace not found")
    meta = json.loads(open(meta_path, "r", encoding="utf-8").read())
    meta["validation_status"] = "approved"
    meta["status"] = "approved"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    return {"workspace_id": workspace_id, "status": "approved"}


@app.post("/workspace/validate")
def workspace_validate(workspace_id: str = Query(..., description="Workspace ID")):
    ws_path = os.path.join(DATA_DIR, "workspaces", workspace_id)
    if not os.path.exists(ws_path):
        raise HTTPException(status_code=404, detail="workspace not found")
    # use ValidationService to run a full validation
    from .services.validation_service import ValidationService

    vs = ValidationService(ws_path)
    results = vs.validate_all()
    # attempt npm build separately
    from .tools.validation import npm_build_check

    results["npm"] = npm_build_check(ws_path)
    # update metadata
    meta_path = os.path.join(ws_path, "workspace.json")
    try:
        meta = json.loads(open(meta_path, "r", encoding="utf-8").read())
        meta["validation_status"] = "validated"
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)
    except Exception as e:
        import logging

        logging.exception("Ignored exception in insights_analysis")
    return results


@app.post("/workspace/export")
def workspace_export(workspace_id: str = Query(..., description="Workspace ID")):
    ws_path = os.path.join(DATA_DIR, "workspaces", workspace_id)
    if not os.path.exists(ws_path):
        raise HTTPException(status_code=404, detail="workspace not found")
    meta_path = os.path.join(ws_path, "workspace.json")
    try:
        meta = json.loads(open(meta_path, "r", encoding="utf-8").read())
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="workspace metadata not found")

    # Prevent exporting workspaces that originate from ephemeral system temp
    # directories. These are usually created by tests/tools and not intended
    # to become distributable project exports.
    try:
        import tempfile

        src = meta.get("project_path")
        if src and os.path.commonpath([src, tempfile.gettempdir()]) == tempfile.gettempdir():
            raise HTTPException(status_code=403, detail="workspace source is ephemeral; export not allowed")
    except HTTPException:
        raise
    except Exception:
        # if anything goes wrong determining tempdir, fall back to validation check
        pass

    if meta.get("validation_status") != "approved":
        raise HTTPException(
            status_code=403, detail="workspace not approved for export"
        )
    # prefer a human-friendly archive name using the workspace `name` if available
    name = meta.get("name") or workspace_id
    # sanitize name for filesystem
    import re

    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", name)
    out_zip = os.path.join(DATA_DIR, "artifacts", f"{safe_name}_{workspace_id}.zip")
    res = exporter.export_workspace(ws_path, out_zip)
    return res


@app.post("/graph/build")
def graph_build(path: str = Query(..., description="Path to build graph from")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    gp = os.path.join(DATA_DIR, "graphs", "project.gpickle")
    gs = GraphService(path, gp)
    res = gs.build_graph()
    return res


@app.get("/repo/summaries")
def repo_summaries(path: str = Query(..., description="Path to the repository")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    rs = RepoSummaries(path)
    return {
        "functions": rs.function_summaries(),
        "classes": rs.class_summaries(),
        "modules": rs.module_summary(),
    }


@app.get("/projects/summary")
def project_summary(path: str = Query(..., description="Absolute path to the project")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    ps = ProjectSummarizer(path)
    summ = ps.summarize()
    return summ


@app.post("/workflow/run")
def workflow_run(path: str = Query(..., description="Path to run workflow on")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    wf = Workflow("project_ingest")

    def scan_node(ctx):
        idx_path = os.path.join(DATA_DIR, "indexes", "index.json")
        ps = ProjectScanner(path, idx_path)
        changed = ps.scan()
        return {"changed": list(changed.keys())}

    def index_node(ctx):
        idxp = os.path.join(DATA_DIR, "indexes", "embeddings.json")
        idx = Indexer(path, idxp)
        files = ctx.get("scan_node", {}).get("changed") or []
        if not files:
            # index all
            files = []
            for root, _dirs, fns in os.walk(path):
                for fn in fns:
                    if fn.endswith((".py", ".js", ".ts", ".md", ".json")):
                        files.append(os.path.join(root, fn))
        idx.index_files(files)
        return {"indexed": len(files)}

    def graph_node(ctx):
        gp = os.path.join(DATA_DIR, "graphs", "project.gpickle")
        gs = GraphService(path, gp)
        return gs.build_graph()

    wf.add_node("scan_node", scan_node)
    wf.add_node("index_node", index_node)
    wf.add_node("graph_node", graph_node)

    res = wf.run({})
    return res


@app.post("/workflow/state_run")
def workflow_state_run(task: dict = Body(...), workspace_id: Optional[str] = Query(None)):
    try:
        return _run_workflow(task, workspace_id)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Workflow failed: {str(e)}")


def _run_workflow(task: dict, workspace_id: str = None, run_id: str = None):
    """Shared workflow runner used by both synchronous and streaming endpoints.

    If `run_id` is provided and a persisted record exists, it will be reused.
    Returns the workflow result dict (same as previous `/workflow/state_run`).
    """
    from .services.state_graph import StateGraph, State

    # prepare tools and agents
    tools = {
        "memory": memory_manager,
        "observability": observability,
        "agent_metrics": agent_metrics,
        "provider_router": provider_router,
        "workspace_manager": workspace_manager,
        "patch_ledger": patch_ledger,
        "sqlite_store": sqlite_store,
        "index_manager": index_manager,
        "symbol_indexer": symbol_indexer,
        "dependency_manager": dependency_manager,
        "context_bundler": context_bundler,
    }
    if workspace_id:
        ws_path = os.path.join(DATA_DIR, "workspaces", workspace_id)
        tools["workspace_root"] = ws_path
    agent = SupervisorAgent(settings, tools)

    # run id and persisted record (may be pre-created by streaming endpoint)
    if not run_id:
        run_id = str(uuid.uuid4())
    raw = sqlite_store.get(f"wf:{run_id}")
    if raw:
        try:
            wf_record = json.loads(raw)
        except Exception:
            wf_record = None
    else:
        wf_record = None
    if not wf_record:
        wf_record = {
            "run_id": run_id,
            "task": task,
            "workspace_id": workspace_id,
            "status": "running",
            "current_state": "build_context",
            "history": [],
            "created_at": time.time(),
            "start_time": time.time(),
            # standardized metadata placeholders
            "end_time": None,
            "duration": None,
            "model_used": [],
            "tools_used": [],
            "context_size": None,
            "files_accessed": [],
            "validation_results": None,
            "errors": [],
        }
        try:
            sqlite_store.set(f"wf:{run_id}", json.dumps(wf_record))
        except Exception:
            pass

    # create state graph
    sg = StateGraph()

    def build_context(ctx):
        try:
            cb = agent.context.build_context(task)
            # persist state update
            try:
                wf_record["current_state"] = "build_context"
                wf_record["history"].append({"state": "build_context", "output": {"context_bundle": cb}, "ts": time.time()})
                sqlite_store.set(f"wf:{run_id}", json.dumps(wf_record))
            except Exception:
                pass
            return {"context_bundle": cb}
        except Exception as e:
            return {"error": str(e)}

    def run_coder(ctx):
        try:
            # ensure coder receives run_id for ledger linkage
            task_with_run = dict(task)
            try:
                task_with_run["_run_id"] = run_id
            except Exception:
                pass
            p = agent.coder.generate_patch(task_with_run, ctx.get("context_bundle"))
            try:
                wf_record["current_state"] = "coder"
                # persist richer patch metadata if provided
                out = {"patch": p}
                if isinstance(p, dict):
                    out = {"patch": p, "patch_id": p.get("patch_id"), "files_meta": p.get("files_meta")}
                wf_record.setdefault("history", []).append({"state": "coder", "output": out, "ts": time.time()})
                sqlite_store.set(f"wf:{run_id}", json.dumps(wf_record))
            except Exception:
                pass
            return {"patch": p}
        except Exception as e:
            return {"error": str(e)}

    def run_validator(ctx):
        try:
            v = agent.validator.validate_patch(ctx.get("patch"))
            try:
                wf_record["current_state"] = "validator"
                wf_record.setdefault("history", []).append({"state": "validator", "output": {"validation": v}, "ts": time.time()})
                sqlite_store.set(f"wf:{run_id}", json.dumps(wf_record))
            except Exception:
                pass
            return {"validation": v}
        except Exception as e:
            return {"error": str(e)}

    def run_reviewer(ctx):
        try:
            r = agent.reviewer.review(ctx.get("patch"), ctx.get("validation"))
            try:
                wf_record["current_state"] = "reviewer"
                wf_record.setdefault("history", []).append({"state": "reviewer", "output": {"review": r}, "ts": time.time()})
                # persist pending approval if not approved
                if not r.get("approved", False):
                    wf_record["status"] = "pending_approval"
                sqlite_store.set(f"wf:{run_id}", json.dumps(wf_record))
            except Exception:
                pass
            return {"review": r}
        except Exception as e:
            return {"error": str(e)}

    sg.add_state(State("build_context", build_context), start=True)
    sg.add_state(State("coder", run_coder))
    sg.add_state(State("validator", run_validator))
    sg.add_state(State("reviewer", run_reviewer), end=True)

    # transitions: build_context -> coder -> validator -> reviewer (end)
    sg.states["build_context"].add_transition("coder")
    sg.states["coder"].add_transition("validator")
    sg.states["validator"].add_transition("reviewer")

    res = sg.run({})
    # finalize workflow record
    try:
        wf_record["status"] = "completed"
        wf_record["completed_at"] = time.time()
        wf_record["end_time"] = wf_record["completed_at"]
        # compute duration
        try:
            wf_record["duration"] = wf_record["end_time"] - wf_record.get("start_time", wf_record.get("created_at", wf_record["end_time"]))
        except Exception:
            wf_record["duration"] = None
        # derive metadata from history
        models = set()
        tools = set()
        files = set()
        validations = []
        ctx_size = None
        errs = []
        for h in wf_record.get("history", []):
            out = h.get("output") or {}
            if isinstance(out, dict):
                # model hints
                if out.get("model"):
                    models.add(out.get("model"))
                if out.get("models") and isinstance(out.get("models"), list):
                    for m in out.get("models"):
                        models.add(m)
                # tools hints
                if out.get("files_meta"):
                    tools.add("patch_apply")
                if out.get("context_bundle"):
                    tools.add("context_builder")
                    cb = out.get("context_bundle")
                    if isinstance(cb, dict):
                        ctx_size = max(ctx_size or 0, len(cb.keys()))
                    elif isinstance(cb, list):
                        ctx_size = max(ctx_size or 0, len(cb))
                # files
                if out.get("files") and isinstance(out.get("files"), list):
                    for f in out.get("files"):
                        files.add(f)
                if out.get("patch") and isinstance(out.get("patch"), dict):
                    fm = out.get("patch").get("files_meta") or out.get("patch").get("files")
                    if isinstance(fm, list):
                        for f in fm:
                            files.add(f)
                # validation
                if out.get("validation") is not None:
                    validations.append(out.get("validation"))
            # errors
            if h.get("error"):
                errs.append(h.get("error"))
        wf_record["model_used"] = list(models)
        wf_record["tools_used"] = list(tools)
        wf_record["files_accessed"] = list(files)
        wf_record["validation_results"] = validations or None
        wf_record["context_size"] = ctx_size
        wf_record["errors"] = errs
        sqlite_store.set(f"wf:{run_id}", json.dumps(wf_record))
        # if coder produced a patch with snapshot info, record mapping in VersionManager
        try:
            for h in wf_record.get("history", []):
                if h.get("state") == "coder":
                    out = h.get("output") or {}
                    # support both {patch: {}} or direct dict
                    if isinstance(out.get("patch"), dict):
                        p = out.get("patch")
                    else:
                        p = out
                    patch_id = p.get("patch_id")
                    snapshot = p.get("snapshot") or (p.get("files_meta") and p.get("files_meta").get("snapshot"))
                    if snapshot:
                        try:
                            version_manager.record(run_id, wf_record.get("workspace_id"), snapshot, patch_id=patch_id)
                        except Exception:
                            pass
                    break
        except Exception:
            pass
        # best-effort metrics recording for agents involved in the workflow
        try:
            if agent_metrics:
                total = wf_record.get("completed_at", time.time()) - wf_record.get("created_at", wf_record.get("completed_at", time.time()))
                agent_metrics.record("supervisor", float(total), True)
                # mark coder/validator/reviewer as run (approx)
                agent_metrics.record("coder", 0.001, True)
                agent_metrics.record("validator", 0.001, True)
                agent_metrics.record("reviewer", 0.001, True)
        except Exception:
            pass
    except Exception:
        pass
    # attach run_id to result so clients can query for recovery
    res["_run_id"] = run_id
    # log history
    try:
        observability.log_event("info", {"task": task, "history": res.get("_history")})
    except Exception:
        pass
    return res


@app.get("/workflow/status")
def workflow_status(run_id: str = Query(..., description="Run ID")):
    """Retrieve persisted workflow run record by run_id."""
    k = f"wf:{run_id}"
    try:
        v = sqlite_store.get(k)
        if not v:
            raise HTTPException(status_code=404, detail="run not found")
        return json.loads(v)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/insights/graph")
def insights_graph(path: str = Query(..., description="Path to the repository")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    from .services.repo_insights import RepoInsights

    ri = RepoInsights(path)
    g = ri.build_graph()
    return g


@app.get("/insights/analysis")
def insights_analysis(path: str = Query(..., description="Path to the repository")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    from .services.repo_insights import RepoInsights

    ri = RepoInsights(path)
    return {
        "dead_code": ri.dead_code(),
        "duplicates": ri.duplicate_code(),
        "complexity": ri.complexity_scores(),
        "maintainability": ri.maintainability(),
    }


@app.get("/kg/query")
def kg_query(path: str = Query(..., description="Path to the repository"), q: str = Query(..., min_length=1), top_k: int = Query(10, ge=1, le=100)):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    from .services.knowledge_graph import KnowledgeGraphService

    kg = KnowledgeGraphService(path)
    return {"results": kg.query(q, top_k=top_k)}


@app.get("/kg/relations")
def kg_relations(path: str = Query(..., description="Path to the repository"), kind: str = Query(..., description="Kind: symbol, file, module, repo"), identifier: Optional[str] = Query(None)):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    from .services.knowledge_graph import KnowledgeGraphService

    kg = KnowledgeGraphService(path)
    if kind == "symbol":
        return kg.relations_by_symbol(identifier)
    if kind == "file":
        return kg.relations_by_file(identifier)
    if kind == "module":
        return kg.relations_by_module(identifier)
    if kind == "repo":
        return kg.relations_by_repo()
    raise HTTPException(status_code=400, detail="unknown kind")


@app.get("/ollama/status")
def ollama_status():
    try:
        from .core.providers import ProviderFactory
        pf = ProviderFactory(getattr(settings, "OLLAMA_BASE_URL", None))
        return pf.ping()
    except requests.exceptions.Timeout:
        return {"ok": False, "error": "Ollama timeout – is the service running?"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.post("/approval/request-changes")
def approval_request_changes(
    run_id: str = Query(..., description="Run ID"),
    reason: str = Query("changes requested"),
    actor: str = Query("reviewer")
):
    raw = sqlite_store.get(f"wf:{run_id}")
    if not raw:
        raise HTTPException(status_code=404, detail="run not found")
    rec = json.loads(raw)
    rec["status"] = "changes_requested"
    rec.setdefault("history", []).append(
        {
            "state": "approval",
            "action": "request_changes",
            "actor": actor,
            "reason": reason,
            "ts": time.time(),
        }
    )
    sqlite_store.set(f"wf:{run_id}", json.dumps(rec))
    # ledger record per patch
    try:
        for h in rec.get("history", []):
            if h.get("state") == "coder" and h.get("output"):
                p = h.get("output")
                patch_id = p.get("patch_id") if isinstance(p, dict) else None
                if patch_id:
                    patch_ledger.record(
                        patch_id,
                        {
                            "requested_changes": True,
                            "actor": actor,
                            "reason": reason,
                            "run_id": run_id,
                        },
                    )
    except Exception:
        pass
    return {"ok": True}


@app.get("/approval/status")
def approval_status(run_id: str = Query(..., description="Run ID")):
    raw = sqlite_store.get(f"wf:{run_id}")
    if not raw:
        raise HTTPException(status_code=404, detail="run not found")
    rec = json.loads(raw)
    entries = patch_ledger.list_for_run(run_id)
    return {"workflow": rec, "ledger": entries}


@app.get("/graph/files")
def graph_files(path: str = Query(..., description="Path to the repository")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    from .services.knowledge_graph import KnowledgeGraphService

    kg = KnowledgeGraphService(path)
    return {"files": kg.list_files()}


@app.get("/graph/functions")
def graph_functions(path: str = Query(..., description="Path to the repository")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    from .services.knowledge_graph import KnowledgeGraphService

    kg = KnowledgeGraphService(path)
    return {"functions": kg.list_functions()}


@app.get("/graph/classes")
def graph_classes(path: str = Query(..., description="Path to the repository")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    from .services.knowledge_graph import KnowledgeGraphService

    kg = KnowledgeGraphService(path)
    return {"classes": kg.list_classes()}


@app.get("/graph/dependencies")
def graph_dependencies(path: str = Query(..., description="Path to the repository")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    from .services.knowledge_graph import KnowledgeGraphService

    kg = KnowledgeGraphService(path)
    return {"dependencies": kg.list_dependencies()}


@app.get("/approval/preview")
def approval_preview(run_id: str = Query(..., description="Run ID")):
    raw = sqlite_store.get(f"wf:{run_id}")
    if not raw:
        raise HTTPException(status_code=404, detail="run not found")
    rec = json.loads(raw)
    # find coder output
    for h in rec.get("history", []):
        if h.get("state") == "coder" and h.get("output"):
            return {"ok": True, "coder_output": h.get("output")}
    return {"ok": False, "message": "no coder output found"}


@app.post("/approval/approve")
def approval_approve(run_id: str = Query(..., description="Run ID"), actor: str = Query("system")):
    raw = sqlite_store.get(f"wf:{run_id}")
    if not raw:
        raise HTTPException(status_code=404, detail="run not found")
    rec = json.loads(raw)
    # record approval in ledger for patches
    entries = []
    for h in rec.get("history", []):
        if h.get("state") == "coder" and h.get("output"):
            p = h.get("output")
            patch_id = None
            if isinstance(p, dict):
                patch_id = p.get("patch_id")
            if patch_id:
                patch_ledger.record(
                    patch_id, {"approved": True, "actor": actor, "run_id": run_id}
                )
                entries.append(patch_id)
    rec["status"] = "approved"
    rec["approved_at"] = time.time()
    sqlite_store.set(f"wf:{run_id}", json.dumps(rec))
    # link version if snapshot present
    try:
        for h in rec.get("history", []):
            if h.get("state") == "coder" and h.get("output"):
                p = h.get("output")
                snapshot = None
                patch_id = None
                if isinstance(p, dict):
                    snapshot = p.get("snapshot")
                    patch_id = p.get("patch_id")
                if snapshot and rec.get("workspace_id"):
                    try:
                        version_manager.record(
                            run_id, rec.get("workspace_id"), snapshot, patch_id=patch_id
                        )
                    except Exception:
                        pass
    except Exception:
        pass
    return {"ok": True, "approved_patches": entries}


@app.post("/approval/reject")
def approval_reject(run_id: str = Query(..., description="Run ID"), reason: str = Query("rejected"), actor: str = Query("system")):
    raw = sqlite_store.get(f"wf:{run_id}")
    if not raw:
        raise HTTPException(status_code=404, detail="run not found")
    rec = json.loads(raw)
    rec["status"] = "rejected"
    rec["rejected_at"] = time.time()
    rec["rejected_reason"] = reason
    sqlite_store.set(f"wf:{run_id}", json.dumps(rec))
    # ledger entry
    for h in rec.get("history", []):
        if h.get("state") == "coder" and h.get("output"):
            p = h.get("output")
            patch_id = p.get("patch_id") if isinstance(p, dict) else None
            if patch_id:
                patch_ledger.record(
                    patch_id,
                    {
                        "approved": False,
                        "actor": actor,
                        "reason": reason,
                        "run_id": run_id,
                    },
                )
    return {"ok": True}


@app.get("/approval/audit")
def approval_audit(run_id: str = Query(..., description="Run ID")):
    # return ledger entries for run
    entries = patch_ledger.list_for_run(run_id)
    return {"ok": True, "entries": entries}


@app.get("/diagnostics/unified")
def diagnostics_unified(path: Optional[str] = Query(None)):
    out = {"ok": True}
    # provider health
    try:
        out["provider_health"] = provider_health.list_status()
    except Exception as e:
        out["provider_health"] = {"ok": False, "error": str(e)}
    # agent health (metrics)
    try:
        out["agent_metrics"] = agent_metrics.list_all()
    except Exception as e:
        out["agent_metrics"] = {"ok": False, "error": str(e)}
    # memory health
    try:
        out["memory"] = (
            memory_v2.summary() if hasattr(memory_v2, "summary") else {"ok": True}
        )
    except Exception as e:
        out["memory"] = {"ok": False, "error": str(e)}
    # retrieval health
    try:
        out["retriever"] = {"available": retriever is not None}
    except Exception as e:
        out["retriever"] = {"ok": False, "error": str(e)}
    # graph health
    try:
        if path and os.path.exists(path):
            gs = GraphService(path, os.path.join(DATA_DIR, "graphs", "project.gpickle"))
            g = gs.build_graph()
            out["graph"] = g
        else:
            out["graph"] = {"ok": True}
    except Exception as e:
        out["graph"] = {"ok": False, "error": str(e)}
    return out


@app.post("/export/generate_docs")
def export_generate_docs():
    exp_dir = os.path.join(DATA_DIR, "exports")
    os.makedirs(exp_dir, exist_ok=True)
    files = {
        "README.md": "# Project README\n\nGenerated by Exporter",
        "USER_GUIDE.md": "# User Guide\n\nUsage instructions",
        "PROJECT_SUMMARY.md": "# Project Summary\n\nAuto-generated summary",
        "ARCHITECTURE.md": "# Architecture\n\nSystem architecture overview",
        "CHANGELOG.md": "# Changelog\n\n- initial",
        "KNOWN_LIMITATIONS.md": "# Known Limitations\n\n- none listed",
    }
    for fn, content in files.items():
        p = os.path.join(exp_dir, fn)
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
    return {"ok": True, "exported_to": exp_dir}


@app.post("/export/snapshot")
def export_snapshot(workspace_id: str = Query(..., description="Workspace ID"), snapshot_name: str = Query(..., description="Snapshot name")):
    ws_path = os.path.join(DATA_DIR, "workspaces", workspace_id)
    if not os.path.exists(ws_path):
        raise HTTPException(status_code=404, detail="workspace not found")
    meta_path = os.path.join(ws_path, "workspace.json")
    try:
        meta = json.loads(open(meta_path, "r", encoding="utf-8").read())
        if meta.get("validation_status") != "approved":
            raise HTTPException(
                status_code=403, detail="workspace not approved for export"
            )
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="workspace metadata not found")
    out_zip = os.path.join(
        DATA_DIR, "exports", f"snapshot_{workspace_id}_{snapshot_name}.zip"
    )
    os.makedirs(os.path.dirname(out_zip), exist_ok=True)
    try:
        res = exporter.export_workspace(ws_path, out_zip)
        return {"ok": True, "path": out_zip, "result": res}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/export/version")
def export_version(run_id: str = Query(..., description="Run ID")):
    v = version_manager.get(run_id)
    if not v:
        raise HTTPException(status_code=404, detail="version not found")
    ws = v.get("workspace_id")
    snap = v.get("snapshot")
    if not ws or not snap:
        raise HTTPException(status_code=400, detail="invalid version record")
    out_zip = os.path.join(DATA_DIR, "exports", f"version_{run_id}.zip")
    ws_path = os.path.join(DATA_DIR, "workspaces", ws)
    meta_path = os.path.join(ws_path, "workspace.json")
    try:
        meta = json.loads(open(meta_path, "r", encoding="utf-8").read())
        if meta.get("validation_status") != "approved":
            raise HTTPException(
                status_code=403, detail="workspace not approved for export"
            )
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="workspace metadata not found")
    try:
        res = exporter.export_workspace(ws_path, out_zip)
        return {"ok": True, "path": out_zip, "result": res}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/retrieve/contextual")
def retrieve_contextual(q: str = Query(..., min_length=1), top_k: int = Query(5, ge=1, le=20)):
    if retriever is None:
        raise HTTPException(status_code=400, detail="no retriever available")
    from .services.repo_compressor import RepoCompressor

    rc = RepoCompressor(".")
    text = rc.compress_top_files(retriever, q, top_k=top_k)
    return {"context": text}


@app.get("/dashboard/insights")
def dashboard_insights(path: Optional[str] = Query(None)):
    out = {"ok": True}
    try:
        if path and os.path.exists(path):
            from .services.repo_insights import RepoInsights

            ri = RepoInsights(path)
            out["insights"] = ri.maintainability()
        else:
            out["insights"] = {"ok": False, "error": "path missing"}
    except Exception as e:
        out["insights"] = {"ok": False, "error": str(e)}
    return out


@app.get("/dashboard/graph")
def dashboard_graph(path: str = Query(..., description="Path to the repository")):
    if not path:
        raise HTTPException(status_code=400, detail="path required")
    from .services.knowledge_graph import KnowledgeGraphService

    kg = KnowledgeGraphService(path)
    s = kg.build()
    return s


@app.get("/insights/quality")
def insights_quality(path: str = Query(..., description="Path to the repository")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    from .services.repo_quality import RepoQuality

    rq = RepoQuality(path)
    return rq.suggestions()


@app.get("/insights/code_smells")
def insights_code_smells(path: str = Query(..., description="Path to the repository")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    from .services.code_smells import CodeSmells

    cs = CodeSmells(path)
    return cs.suggestions()


@app.post("/agent/execute")
def agent_execute(task: dict = Body(...), workspace_id: Optional[str] = Query(None)):
    # prepare tools
    tools = {
        "memory": memory_manager,
        "observability": observability,
        "provider_router": provider_router,
        "agent_metrics": agent_metrics,
        "workspace_manager": workspace_manager,
        "patch_ledger": patch_ledger,
    }
    if workspace_id:
        ws_path = os.path.join(DATA_DIR, "workspaces", workspace_id)
        tools["workspace_root"] = ws_path
    if retriever:
        tools["retriever"] = retriever
    agent = SupervisorAgent(settings, tools)
    res = agent.handle_task(task)
    return res


@app.post("/chat/stream")
def chat_stream(req: dict = Body(...)):
    # Streaming endpoint that yields SSE-style events with chunks of text
    def event_stream():
        try:
            text = chat_service.send_chat_stream(
                "chat", req.get("messages"), model=req.get("model")
            )
        except requests.exceptions.Timeout:
            yield "data: Ollama timeout – is the service running?\n\n".encode()
            return
        except Exception as e:
            yield f"data: Error: {str(e)}\n\n".encode()
            return
        if not text:
            yield b"data: \n\n"
            return
        # chunk the text into modest slices
        chunk_size = 256
        i = 0
        while i < len(text):
            chunk = text[i : i + chunk_size]
            s = f"data: {chunk}\n\n"
            yield s.encode("utf-8")
            i += chunk_size

    from fastapi.responses import StreamingResponse

    # also log full response to memory after generating (with timeout protection)
    try:
        text = chat_service.send_chat_stream(
            "chat", req.get("messages"), model=req.get("model")
        )
    except Exception:
        text = None
    if text:
        try:
            import uuid
            run_id = str(uuid.uuid4())
            memory_manager.log_run(
                run_id,
                {
                    "type": "chat_stream",
                    "messages": req.get("messages"),
                    "response": text,
                    "time": time.time(),
                },
            )
        except Exception:
            pass

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.post("/chat")
def chat(req: dict = Body(...)):
    # simple chat endpoint used in tests
    try:
        res = chat_service.send_chat(
            "chat", req.get("messages") or [], model=req.get("model")
        )
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=503, detail="Ollama timeout – is the service running?")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    if not res.get("ok"):
        # upstream not available
        raise HTTPException(status_code=503, detail=res.get("error"))
    return res


@app.get("/models")
def models_get():
    cfg_path = os.path.join(DATA_DIR, "models.json")
    cfg = {}
    if os.path.exists(cfg_path):
        try:
            cfg = json.loads(open(cfg_path, "r", encoding="utf-8").read())
        except Exception:
            cfg = {}
    # merge with defaults
    return {
        "env": {
            k: getattr(settings, k)
            for k in [
                "SUPERVISOR_MODEL",
                "CHAT_MODEL",
                "CODER_MODEL",
                "REVIEWER_MODEL",
                "VALIDATOR_MODEL",
                "EMBEDDING_MODEL",
            ]
        },
        "override": cfg,
    }


@app.post("/models")
def models_set(config: dict = Body(...)):
    cfg_path = os.path.join(DATA_DIR, "models.json")
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)
    return {"ok": True}


@app.post("/models/switch")
def models_switch(role: str = Query(..., description="Role (supervisor, chat, coder, reviewer, validator)"), model: str = Query(..., description="Model name")):
    # persist override in models.json
    cfg_path = os.path.join(DATA_DIR, "models.json")
    cfg = {}
    if os.path.exists(cfg_path):
        try:
            cfg = json.loads(open(cfg_path, "r", encoding="utf-8").read())
        except Exception:
            cfg = {}
    cfg[role] = model
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
    return {"ok": True, "role": role, "model": model}


@app.post("/workspace/create")
def create_workspace(path: str = Query(..., description="Path to the project")):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="path not found")
    meta = workspace_manager.create_workspace(path)
    return meta


@app.post("/workspace/snapshot")
def snapshot_workspace(workspace_id: str = Query(..., description="Workspace ID")):
    try:
        snap = workspace_manager.snapshot(workspace_id)
        return snap
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/workspace/rollback")
def workspace_rollback(
    workspace_id: str = Query(..., description="Workspace ID"),
    snapshot_name: str = Query(..., description="Snapshot name"),
    reason: str = Query("manual"),
    actor: str = Query("system")
):
    if not workspace_id or not snapshot_name:
        raise HTTPException(
            status_code=400, detail="workspace_id and snapshot_name required"
        )
    try:
        res = rollback_engine.rollback(
            workspace_id, snapshot_name, reason=reason, actor=actor
        )
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/diagnostics")
def diagnostics(path: Optional[str] = Query(None)):
    prov = {}
    try:
        from .core.providers import ProviderFactory

        pf = ProviderFactory()
        prov = pf.ping()
    except Exception as e:
        prov = {"ok": False, "error": str(e)}
    out = {"data_path": DATA_DIR, "provider": prov}
    if path:
        try:
            from .services.diagnostics_service import repo_health

            out["repo_health"] = repo_health(path)
        except Exception as e:
            out["repo_health"] = {"ok": False, "error": str(e)}
    # add system diagnostics (cpu/memory/gpu)
    try:
        from .services.diagnostics_service import system_diagnostics, gpu_info

        out["system"] = system_diagnostics()
        out["gpu"] = gpu_info()
    except Exception:
        pass
    # indexing status
    try:
        embp = os.path.join(DATA_DIR, "indexes", "embeddings.json")
        if os.path.exists(embp):
            out["indexing"] = {
                "indexed_file": embp,
                "size_bytes": os.path.getsize(embp),
            }
        else:
            out["indexing"] = {"indexed_file": None}
    except Exception:
        pass
    # observability and workflow summaries
    try:
        out["observability"] = observability.aggregate_metrics()
        # list active workflow runs (keys wf:*) and count pending approvals
        wf_keys = [k for k in sqlite_store.list_keys() if k.startswith("wf:")]
        wf_runs = []
        pending = 0
        for k in wf_keys:
            try:
                v = sqlite_store.get(k)
                if not v:
                    continue
                r = json.loads(v)
                wf_runs.append(
                    {
                        "run_id": r.get("run_id"),
                        "status": r.get("status"),
                        "current_state": r.get("current_state"),
                    }
                )
                if r.get("status") == "pending_approval":
                    pending += 1
            except Exception:
                continue
        out["workflows"] = {"runs": wf_runs, "pending_approvals": pending}
        # model assignments
        out["models"] = {
            "chat": settings.CHAT_MODEL,
            "coder": settings.CODER_MODEL,
            "supervisor": settings.SUPERVISOR_MODEL,
            "embedding": settings.EMBEDDING_MODEL,
        }
    except Exception:
        pass
    return out


@app.get("/observability/logs")
def observability_logs(limit: int = Query(100, ge=1, le=10000)):
    try:
        logs = observability.recent(limit=limit)
        return {"ok": True, "logs": logs}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.get("/observability/metrics")
def observability_metrics(limit: int = Query(1000, ge=1, le=100000)):
    try:
        metrics = observability.aggregate_metrics(limit=limit)
        return {"ok": True, "metrics": metrics}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.post("/workflow/resume")
def workflow_resume(run_id: str = Query(..., description="Run ID")):
    # Acquire lock for this run
    owner = str(uuid.uuid4())
    if not workflow_locks.acquire(run_id, owner, ttl=30):
        raise HTTPException(status_code=409, detail="run is locked or being resumed")
    try:
        raw = sqlite_store.get(f"wf:{run_id}")
        if not raw:
            raise HTTPException(status_code=404, detail="run not found")
        import json as _json

        rec = _json.loads(raw)
        # reconstruct task and current_state
        task = rec.get("task")
        workspace_id = rec.get("workspace_id")
        current = rec.get("current_state") or "build_context"
        # build tools and agent
        tools = {
            "memory": memory_manager,
            "observability": observability,
            "workspace_manager": workspace_manager,
            "patch_ledger": patch_ledger,
        }
        if workspace_id:
            tools["workspace_root"] = os.path.join(DATA_DIR, "workspaces", workspace_id)
        sup = SupervisorAgent(settings, tools)

        # If reviewer already executed, nothing to do; otherwise try a lightweight resume step:
        hist = rec.get("history", [])
        if any(h.get("state") == "reviewer" for h in hist):
            return {"ok": True, "message": "already reviewed", "run_id": run_id}

        # Attempt a lightweight resume: if patch and validation exist, run reviewer once and persist
        last_patch = None
        last_validation = None
        for h in hist:
            if (
                h.get("state") == "coder"
                and h.get("output")
                and h["output"].get("patch")
            ):
                last_patch = h["output"].get("patch")
            if (
                h.get("state") == "validator"
                and h.get("output")
                and h["output"].get("validation")
            ):
                last_validation = h["output"].get("validation")

        if last_patch is not None and last_validation is not None:
            try:
                r = sup.reviewer.review(last_patch, last_validation)
                rec.setdefault("history", []).append(
                    {"state": "reviewer", "output": {"review": r}, "ts": time.time()}
                )
                if not r.get("approved", False):
                    rec["status"] = "pending_approval"
                else:
                    rec["status"] = "completed"
                    rec["completed_at"] = time.time()
                sqlite_store.set(f"wf:{run_id}", _json.dumps(rec))
                return {"ok": True, "review": r, "run_id": run_id}
            except Exception:
                pass

        # run state graph but skip completed states by checking history
        from .services.state_graph import StateGraph, State

        sg = StateGraph()

        def build_context(ctx):
            # if history has build_context, reuse
            hist = rec.get("history", [])
            for h in hist:
                if h.get("state") == "build_context" and h.get("output"):
                    return h.get("output")
            try:
                cb = sup.context.build_context(task)
                # persist
                rec.setdefault("history", []).append(
                    {
                        "state": "build_context",
                        "output": {"context_bundle": cb},
                        "ts": time.time(),
                    }
                )
                sqlite_store.set(f"wf:{run_id}", _json.dumps(rec))
                return {"context_bundle": cb}
            except Exception as e:
                return {"error": str(e)}

        def run_coder(ctx):
            hist = rec.get("history", [])
            for h in hist:
                if h.get("state") == "coder" and h.get("output"):
                    return h.get("output")
            try:
                p = sup.coder.generate_patch(task, ctx.get("context_bundle"))
                rec.setdefault("history", []).append(
                    {"state": "coder", "output": {"patch": p}, "ts": time.time()}
                )
                sqlite_store.set(f"wf:{run_id}", _json.dumps(rec))
                return {"patch": p}
            except Exception as e:
                return {"error": str(e)}

        def run_validator(ctx):
            hist = rec.get("history", [])
            for h in hist:
                if h.get("state") == "validator" and h.get("output"):
                    return h.get("output")
            try:
                v = sup.validator.validate_patch(ctx.get("patch"))
                rec.setdefault("history", []).append(
                    {
                        "state": "validator",
                        "output": {"validation": v},
                        "ts": time.time(),
                    }
                )
                sqlite_store.set(f"wf:{run_id}", _json.dumps(rec))
                return {"validation": v}
            except Exception as e:
                return {"error": str(e)}

        def run_reviewer(ctx):
            hist = rec.get("history", [])
            for h in hist:
                if h.get("state") == "reviewer" and h.get("output"):
                    return h.get("output")
            try:
                r = sup.reviewer.review(ctx.get("patch"), ctx.get("validation"))
                rec.setdefault("history", []).append(
                    {"state": "reviewer", "output": {"review": r}, "ts": time.time()}
                )
                # if not approved mark pending
                if not r.get("approved", False):
                    rec["status"] = "pending_approval"
                sqlite_store.set(f"wf:{run_id}", _json.dumps(rec))
                return {"review": r}
            except Exception as e:
                return {"error": str(e)}

        sg.add_state(State("build_context", build_context), start=True)
        sg.add_state(State("coder", run_coder))
        sg.add_state(State("validator", run_validator))
        sg.add_state(State("reviewer", run_reviewer))
        sg.states["build_context"].add_transition("coder")
        sg.states["coder"].add_transition("validator")
        sg.states["validator"].add_transition("reviewer")
        sg.states["reviewer"].add_transition(
            "coder",
            condition=lambda ctx: not ctx.get("review", {}).get("approved", False),
            retry=1,
            backoff=0.1,
        )

        res = sg.run({})
        # Ensure reviewer step recorded: if not, attempt to run reviewer once using persisted patch/validation
        try:
            hist = rec.get("history", [])
            if not any(h.get("state") == "reviewer" for h in hist):
                last_patch = None
                last_validation = None
                for h in hist:
                    if (
                        h.get("state") == "coder"
                        and h.get("output")
                        and h["output"].get("patch")
                    ):
                        last_patch = h["output"].get("patch")
                    if (
                        h.get("state") == "validator"
                        and h.get("output")
                        and h["output"].get("validation")
                    ):
                        last_validation = h["output"].get("validation")
                if last_patch is not None and last_validation is not None:
                    try:
                        r = sup.reviewer.review(last_patch, last_validation)
                        rec.setdefault("history", []).append(
                            {
                                "state": "reviewer",
                                "output": {"review": r},
                                "ts": time.time(),
                            }
                        )
                        if not r.get("approved", False):
                            rec["status"] = "pending_approval"
                        else:
                            rec["status"] = "completed"
                            rec["completed_at"] = time.time()
                        sqlite_store.set(f"wf:{run_id}", _json.dumps(rec))
                    except Exception:
                        pass
            # finalize
            if "completed_at" not in rec:
                rec["status"] = "completed"
                rec["completed_at"] = time.time()
            sqlite_store.set(f"wf:{run_id}", _json.dumps(rec))
        except Exception:
            pass
        return res
    finally:
        workflow_locks.release(run_id, owner)


@app.get("/providers/status")
def providers_status():
    # build status from provider_router and provider_health
    out = {}
    try:
        provs = provider_router.providers
        statuses = provider_health.list_status()
        out["providers"] = list(provs.keys())
        out["status"] = {s.get("name", "unknown"): s for s in statuses}
        return out
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/metrics/agents")
def metrics_agents():
    try:
        return {"ok": True, "agents": agent_metrics.list_all()}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.post("/memory/add")
def memory_add(id: str = Query(..., description="Memory ID"), kind: str = Query(..., description="Memory kind"), data: dict = Body(..., description="Memory data")):
    try:
        memory_v2.add_memory(id, kind, data)
        return {"ok": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/memory/query")
def memory_query(kind: Optional[str] = Query(None), q: Optional[str] = Query(None), limit: int = Query(20, ge=1, le=1000)):
    try:
        res = memory_v2.query_memories(kind=kind, q=q, limit=limit)
        return {"ok": True, "results": res}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/retrieve")
def retrieve(q: str = Query(..., min_length=1), mode: str = Query("hybrid", regex="^(hybrid|semantic|keyword|path|symbol|function|class)$"), top_k: int = Query(10, ge=1, le=100)):
    """Unified retrieval endpoint. mode in ['hybrid','semantic','keyword','path','symbol','function','class']"""
    if retriever is None and embedding_adapter is None:
        raise HTTPException(
            status_code=400, detail="no index available; run /projects/index first"
        )
    if mode == "hybrid" or mode == "semantic":
        if hasattr(retriever, "semantic_search"):
            return {
                "results": retriever.semantic_search(q, top_k=top_k)
                if mode == "semantic"
                else retriever.query(q, top_k=top_k)
            }
    if mode == "keyword":
        return {"results": retriever.keyword_search(q, top_k=top_k)}
    if mode == "path":
        return {"results": retriever.path_search(q, top_k=top_k)}
    if mode == "symbol":
        return {"results": retriever.symbol_search(q, top_k=top_k)}
    if mode == "function":
        return {"results": retriever.function_search(q, top_k=top_k)}
    if mode == "class":
        return {"results": retriever.class_search(q, top_k=top_k)}
    raise HTTPException(status_code=400, detail="unknown mode")


@app.get("/system")
def system():
    try:
        from .services.diagnostics_service import system_diagnostics
        sys = system_diagnostics()
        return {"ok": True, "system": sys}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/workspaces")
def list_workspaces():
    base = os.path.join(DATA_DIR, "workspaces")
    out = []
    if os.path.exists(base):
        for name in os.listdir(base):
            meta = {}
            try:
                mp = os.path.join(base, name, "workspace.json")
                if os.path.exists(mp):
                    meta = json.loads(open(mp, "r", encoding="utf-8").read())
            except Exception:
                meta = {}
            out.append({"id": name, "meta": meta})
    return {"workspaces": out}


@app.post("/workspace/apply")
def workspace_apply(workspace_id: str = Query(..., description="Workspace ID"), force: bool = Query(False)):
    try:
        res = workspace_manager.apply_workspace(workspace_id, force=force)
        return res
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="workspace not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/runs/{run_id}")
def get_run(run_id: str):
    v = sqlite_store.get(f"run:{run_id}")
    if not v:
        raise HTTPException(status_code=404, detail="run not found")
    try:
        return json.loads(v)
    except Exception:
        return {"raw": v}


@app.get("/runs")
def list_runs():
    keys = sqlite_store.list_keys("run:")
    runs = [k.split(":", 1)[1] for k in keys]
    return {"runs": runs}


@app.get("/workspace/snapshots")
def workspace_snapshots(workspace_id: str = Query(..., description="Workspace ID")):
    try:
        snaps = workspace_manager.list_snapshots(workspace_id)
        return {"snapshots": snaps}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="workspace not found")


@app.post("/workspace/rollback")
def workspace_rollback(workspace_id: str = Query(..., description="Workspace ID"), snapshot_name: str = Query(..., description="Snapshot name")):
    try:
        res = workspace_manager.rollback(workspace_id, snapshot_name)
        return res
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="snapshot or workspace not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/workflow/edit")
def workflow_edit(edits: dict = Body(...), workspace_id: str = Query(..., description="Workspace ID")):
    """Run the edit -> validate -> review loop for a set of edits in a workspace.

    edits: {"edits": [{"path": "rel/path.py", "content": "..."}, ...]}
    """
    # Build task and run SupervisorAgent
    task = {
        "intent": "edit",
        "edits": edits.get("edits", []),
        "task": edits.get("summary", "apply edits"),
    }
    tools = {"memory": memory_manager}
    if workspace_id:
        ws_path = os.path.join(DATA_DIR, "workspaces", workspace_id)
        tools["workspace_root"] = ws_path
    if retriever:
        tools["retriever"] = retriever
    agent = SupervisorAgent(settings, tools)
    res = agent.handle_task(task)
    # res already includes validation and review per SupervisorAgent
    return res