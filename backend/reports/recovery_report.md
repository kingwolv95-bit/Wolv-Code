Recovery Report

Overview:
- Implemented basic workflow persistence and recovery inspection for StateGraph-based edit workflows.
- Workflow run records are persisted to the project's SQLite store (data/meta/store.db) under keys: `wf:<run_id>`.
- Each persisted record contains: run_id, task, workspace_id, status, current_state, history (state outputs), timestamps.

How it works:
- When `/workflow/state_run` is invoked, a `run_id` is generated and a record is written to `sqlite_store` immediately.
- After each state completes (build_context, coder, validator, reviewer), the handler appends an entry to the `history` and updates `current_state` and `status`.
- If reviewer returns `approved: false`, the workflow record is marked `pending_approval` so the system can identify runs awaiting human action.
- On completion the record status is set to `completed` and a `completed_at` timestamp is stored.

APIs:
- `POST /workflow/state_run` -> runs workflow and returns `_run_id` in the response.
- `GET /workflow/status?run_id=<id>` -> returns persisted workflow record JSON.
- `GET /diagnostics` -> includes `workflows` summary (runs list + pending approvals count) and `observability` metrics.

Simulation of interruption and recovery:
1. Start a state_run with a workspace and note the returned `_run_id`.
2. Kill the application or restart the server before the workflow completes.
3. Start the server again; call `GET /workflow/status?run_id=<id>` to inspect the persisted record and determine `current_state` and `status`.
4. To resume, re-POST the same task to `/workflow/state_run` with the original `workspace_id` (current behavior will re-run the sequence and append a new run). A more advanced resume-from-state can be implemented later.

Limitations and next steps:
- Current recovery supports inspection and identification of pending approvals; automatic resume-from-intermediate-state is not yet implemented.
- Recommendation: add a `POST /workflow/resume` endpoint that accepts a `run_id` and resumes from `current_state` using persisted context bundle and partial outputs.
- Recommendation: add locking to prevent duplicate concurrent resumes of the same run.

Location of persisted data:
- SQLite DB: `data/meta/store.db` (key/value cache table stores `wf:<run_id>` records)
- Observability logs: `data/meta/store.db` logs table

