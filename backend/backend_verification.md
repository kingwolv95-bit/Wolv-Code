# Backend Verification Report

Summary: Ran backend verification via `verify_backend.py` against `http://localhost:8000`. Output saved to `backend_verification_output.json`.

Summary results

- GET /health: 200 — body: {"status":"ok"} — duration ~2.04s
- POST /workflow/state_run: 404 — body: {"detail":"Not Found"} — duration ~2.06s
- POST /workflow/stream_run: 404 — events: ["{\"detail\":\"Not Found\"}"]
- POST /graph/build: 404 — body: {"detail":"Not Found"} — duration ~2.05s
- GET /projects/summary: 404 — body: {"detail":"Project not found"}
- GET /repo/summaries: 404 — body: {"detail":"Not Found"}
- GET /search: 404 — body: {"detail":"Not Found"}

Observations

- The health endpoint is reachable and returns OK.
- Multiple higher-level API endpoints required by the frontend returned 404.
- `POST /workflow/state_run` did not return a `run_id` (response 404), preventing follow-up status checks.
- SSE endpoint `POST /workflow/stream_run` returned 404 immediately (no valid event stream).

Artifacts

- Raw JSON output: `backend_verification_output.json` (in this folder).

Next steps

- Start the backend with: `cd backend && uvicorn backend.app.main:app --reload --port 8000`.
- Re-run verification: `python verify_backend.py` and capture output.
- If endpoints still 404, fetch OpenAPI (`/openapi.json`) and reconcile route names with frontend API wrappers.
