# Architecture — AI Software Factory (Phase 1)

This document describes the Phase 1 architecture implemented in this repository.

Core components:

- Backend (FastAPI): `backend/app` — API surface, agent orchestration, indexing, workspace management, export, diagnostics.
- Frontend (Next.js): `frontend/` — minimal dashboard and chat UI (shell for Phase 1).
- Local LLM Provider integration: Ollama wrappers in `backend/app/core/provider_interface.py` and `backend/app/core/providers.py`.
- Embeddings: local TF-IDF fallback (`backend/app/tools/embedding.py`) and a remote-capable adapter via `backend/app/core/embedding_factory.py` and `backend/app/core/remote_embeddings.py`.
- Retrieval: `backend/app/tools/retrieval.py` (hybrid semantic + keyword).
- Indexing: `backend/app/services/indexer.py` and `backend/app/services/project_scanner.py` (incremental scanner).
- Workspace isolation: `backend/app/services/workspace_manager.py` (create/snapshot/apply/rollback workspaces).
- Agents: Supervisor, Context, Coder, Validator, Reviewer in `backend/app/agents/`.
- Memory & runs: `backend/app/services/memory.py` backed by `backend/app/storage/sqlite_store.py`.
- Exporter and graph services: `backend/app/services/exporter.py`, `backend/app/services/graph_service.py`.

Design principles:
- Local-first: defaults use local TF-IDF and Ollama if available.
- Provider abstraction: `ProviderFactory`/`ModelFactory` and `ProviderInterface` allow swapping providers.
- Workspace isolation: edits operate on managed workspaces and require approval before applying.
- Structured outputs: agents return typed `AgentResult` objects.

Phase 1 limitations and next steps are described in `docs/PROJECT_SUMMARY.md`.
# Architecture

Phase 1 architecture focuses on modular, tool-driven agents. Key components:

- `backend/app/core` — configuration and provider factories
- `backend/app/tools` — deterministic tools (file, AST, embedding)
- `backend/app/services` — project scanning and workspace management
- `backend/app/agents` — Supervisor, Context, Coder, Validator, Reviewer
- `frontend` — minimal Next.js UI

Design emphasizes retrieval, deterministic tools, and workspace isolation.
