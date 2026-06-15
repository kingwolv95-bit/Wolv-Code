# User Guide — AI Software Factory (Phase 1)

Quickstart:

1. Copy `.env.example` to `.env` and edit values (model names, `OLLAMA_BASE_URL`).
2. Start the backend:

```bash
python -m pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

3. Start the frontend:

```bash
cd frontend
npm install
npm run dev
```

4. Open the UI at `http://localhost:3000` and API at `http://localhost:8000`.

Core workflows:

- Project indexing: `POST /projects/index` or `POST /projects/scan` to incrementally index a repository into the local embedding store.
- Workspace creation: `POST /workspace/create` to copy a project into an isolated workspace.
- Edit workflow: `POST /workflow/edit` (or `/agent/execute`) runs the Supervisor -> Coder -> Validator -> Reviewer sequence and returns a structured result. Approved changes can be applied with `POST /workspace/apply`.
- Export: `POST /workspace/export` creates a ZIP artifact of the approved workspace state.
- Diagnostics: `GET /diagnostics` and `GET /system` show provider and system health.

Notes:
- The system uses SQLite under `data/meta/store.db` for run and metadata storage.
- Embeddings default to a local TF-IDF fallback. A remote embedding provider can be configured via `.env` (e.g. `nomic-embed-text`).
# User Guide

1. Copy `.env.example` to `.env` and edit values.
2. Backend: install Python deps and run Uvicorn:

```bash
python -m pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

3. Frontend:

```bash
cd frontend
npm install
npm run dev
```

4. Use the UI at http://localhost:3000 and backend at http://localhost:8000

5. Run unit tests (backend):

```bash
python -m pip install -r backend/requirements.txt
pytest -q backend/tests
```

