Configuration Audit Report

Scope: scan for hardcoded model names, embedding names, provider names, and paths in codebase.

Findings:

- `.env` contains explicit model/provider defaults:
  - `SUPERVISOR_MODEL`, `CHAT_MODEL`, `CODER_MODEL`, `REVIEWER_MODEL`, `VALIDATOR_MODEL` set to `qwen2.5-coder:3b`.
  - `EMBEDDING_MODEL=nomic-embed-text`
  - `OLLAMA_BASE_URL=http://localhost:11434`
  - `DATA_PATH=data`

- `backend/app/core/config.py` previously had hardcoded defaults; now changed to require configuration from `.env` (values are optional and a runtime warning is emitted if critical values are missing).

- Documentation files (`MASTER_CONTRACT.md`) contain example defaults (informational only).

- No other code files contain literal model/provider names besides usages that reference the `settings` object.

Recommendations:

- Keep `.env` for local development defaults but remove production-specific model names from committed `.env` (replace with example `.env.example`).
- Add a checked-in `.env.example` with placeholder values (e.g., `CHAT_MODEL=your-model-here`).
- Enforce startup validation for required settings in `backend/app/core/config.py` or the app startup sequence (raise exception in CI if critical values missing).
- Update README and deployment docs to document required env vars and recommended values.

Next steps completed:

- Updated `backend/app/core/config.py` to remove hardcoded defaults and add runtime warnings.
- Created this `backend/reports/config_audit.md`.
