# Contract Validation Summary

Goal: Compare frontend API wrappers against backend behavior (runtime verification run produced above).

Frontend API wrappers inspected (paths expected):

- `frontend/src/services/api/workflow.api.ts`
  - expects: `POST /workflow/state_run`, `POST /workflow/stream_run`, `GET /workflow/status`
  - runtime: `POST /workflow/state_run` -> 404; `POST /workflow/stream_run` -> 404. No `run_id` produced.

- `frontend/src/services/api/graph.api.ts`
  - expects: `/graph/files`, `/graph/functions`, `/graph/classes`, `/graph/dependencies` (GET query `?path=`).
  - runtime: `POST /graph/build` -> 404; other graph endpoints not exercised but likely impacted by routing.

- `frontend/src/services/api/workspace.api.ts`
  - expects: `POST /workspace/create`, `GET /workspaces`, `POST /workspace/snapshot`, `POST /workspace/apply`, `GET /workspace/snapshots`
  - runtime: workspace endpoints returned 404 in verification runs (workspace-related routes not found).

- `frontend/src/services/api/chat.api.ts`
  - expects: `POST /chat`, `POST /chat/stream`
  - runtime: not directly exercised by verification script; verify manually.

- Other API modules (memory, diagnostics, observability, providers, approval, export)
  - Not exercised; they should be validated against backend OpenAPI.

Conclusions & Recommended Actions

- Several frontend-expected endpoints returned 404. This implies either:
  - The backend is not running the expected router modules, or
  - Route names/paths disagree (dash vs underscore, different prefixes), or
  - Feature flags / initialization conditions prevent handler registration.

- Action plan:
  1. Start backend and fetch `/openapi.json` to get canonical paths.
  2. Generate a table mapping frontend calls -> OpenAPI paths and update frontend wrappers or backend routes to match.
  3. Re-run `verify_backend.py` until `POST /workflow/state_run` returns a `run_id` and `POST /workflow/stream_run` produces SSE events.

- Files to check:
  - `frontend/src/services/api/*.ts` for expected paths and request payload shapes.
  - `backend/app/main.py` (router registration) and any conditional mounting logic.

