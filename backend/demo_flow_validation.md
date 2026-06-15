# Demo Flow Validation

Objective: Validate end-to-end demo flow: select repo/workspace → run workflow → observe SSE updates → complete/approve → export.

Results (based on current backend verification run):

- Backend reachable: PASS (`GET /health` returned 200).
- Repo/workspace selection and indexing: BLOCKED (`GET /projects/summary` and graph build returned 404).
- Run workflow (stateful run): BLOCKED (`POST /workflow/state_run` returned 404 and no `run_id`).
- Streaming updates (SSE): BLOCKED (`POST /workflow/stream_run` returned 404).
- Workflow status polling: NOT RUN (no `run_id` available).
- Approve/export: NOT RUN (downstream steps blocked).

Implications

- The interactive demo UI requires backend endpoints that are currently not reachable; the demo cannot proceed end-to-end until those endpoints are present and returning expected shapes.

Immediate reproduction steps

1. Start backend: `cd backend && uvicorn backend.app.main:app --reload --port 8000`
2. Verify health: `curl http://localhost:8000/health`
3. Fetch OpenAPI: `curl http://localhost:8000/openapi.json -o openapi.json`
4. Re-run verification: `python verify_backend.py` — review `backend_verification_output.json`.

If you want, I can now:
- Re-run the verification after you start/confirm the backend, or
- Fetch and compare `/openapi.json` to the frontend wrappers and patch any small naming mismatches.

