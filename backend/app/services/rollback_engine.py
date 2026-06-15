import time
import json
import uuid


class RollbackEngine:
    """Orchestrates workspace rollback using WorkspaceManager, runs validation, and records an audit entry.

    Expected dependencies provided at init: `sqlite_store`, `workspace_manager`, `validator_agent`, `patch_ledger` (optional)
    """

    def __init__(
        self, sqlite_store, workspace_manager, validator_agent=None, patch_ledger=None
    ):
        self.store = sqlite_store
        self.workspace_manager = workspace_manager
        self.validator_agent = validator_agent
        self.patch_ledger = patch_ledger

    def rollback(
        self,
        workspace_id: str,
        snapshot_name: str,
        reason: str = "manual",
        actor: str = "system",
    ) -> dict:
        audit_id = str(uuid.uuid4())
        started = time.time()
        result = {
            "audit_id": audit_id,
            "workspace_id": workspace_id,
            "snapshot": snapshot_name,
            "reason": reason,
            "actor": actor,
            "started_at": started,
            "status": "pending",
            "validation": None,
            "error": None,
        }

        # persist initial audit
        try:
            self.store.set(f"rollback:{audit_id}", json.dumps(result))
        except Exception:
            pass

        try:
            # perform the restore
            restored = self.workspace_manager.rollback(workspace_id, snapshot_name)
            result["restored"] = restored

            # run validator if available
            if self.validator_agent:
                try:
                    val_res = self.validator_agent.validate_workspace(workspace_id)
                    result["validation"] = val_res
                    result["status"] = "restored_validated"
                except Exception as e:
                    result["validation"] = {"error": str(e)}
                    result["status"] = "restored_validation_failed"
            else:
                result["status"] = "restored"

        except Exception as e:
            result["status"] = "failed"
            result["error"] = str(e)

        result["completed_at"] = time.time()

        # link any related patch ledger entries if provided: naive listing by snapshot_name
        try:
            if self.patch_ledger:
                related = self.patch_ledger.list_for_snapshot(
                    workspace_id, snapshot_name
                )
                result["related_patches"] = related
        except Exception:
            pass

        try:
            self.store.set(f"rollback:{audit_id}", json.dumps(result))
        except Exception:
            pass

        return result
