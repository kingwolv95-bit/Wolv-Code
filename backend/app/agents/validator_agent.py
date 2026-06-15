from typing import Dict, Any
import time
import ast


class ValidatorAgent:
    def __init__(self, tools: Dict[str, Any] = None):
        self.tools = tools or {}

    def validate_patch(self, patch: Dict[str, Any]) -> Dict[str, Any]:
        start = time.time()
        results = {}
        files = patch.get("files", [])
        for f in files:
            try:
                with open(f, "r", encoding="utf-8") as fh:
                    src = fh.read()
                ast.parse(src)
                results[f] = {"syntax": "ok"}
            except Exception as e:
                results[f] = {"syntax": "error", "error": str(e)}
        duration = time.time() - start
        try:
            am = self.tools.get("agent_metrics")
            if am:
                ok = all(v.get("syntax") == "ok" for v in results.values())
                am.record("validator", duration, bool(ok))
        except Exception:
            pass
        out = {"agent": "validator", "results": results}
        # no model used typically, but include tools and context size if present
        try:
            out["context_size"] = len(patch.get("files", []))
        except Exception:
            out["context_size"] = 0
        tools_used = []
        if self.tools.get("agent_metrics"):
            tools_used.append("agent_metrics")
        if self.tools.get("sqlite_store"):
            tools_used.append("sqlite_store")
        out["tools_used"] = tools_used
        out["model_used"] = None
        return out
