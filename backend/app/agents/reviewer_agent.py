from typing import Dict, Any
import time


class ReviewerAgent:
    def __init__(self, tools: Dict[str, Any] = None):
        self.tools = tools or {}

    def review(
        self, patch: Dict[str, Any], validation: Dict[str, Any]
    ) -> Dict[str, Any]:
        start = time.time()
        # Very small reviewer: approves if no validation errors
        results = validation.get("results", {})
        errors = [k for k, v in results.items() if v.get("syntax") != "ok"]
        approved = not bool(errors)
        duration = time.time() - start
        try:
            am = self.tools.get("agent_metrics")
            if am:
                am.record("reviewer", duration, approved)
        except Exception:
            pass
        out = {"approved": approved, "issues": errors}
        # include context size (number of files reviewed)
        try:
            out["context_size"] = len(results)
        except Exception:
            out["context_size"] = 0
        out["tools_used"] = ["agent_metrics"] if self.tools.get("agent_metrics") else []
        out["model_used"] = None
        return out
