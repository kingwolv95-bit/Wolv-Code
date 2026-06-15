import uuid
import time
import os
from typing import Dict, Any, List

from ..core.providers import ModelFactory
from ..core.prompting import render_prompt
from ..agents.context_agent import ContextAgent
from ..agents.coder_agent import CoderAgent
from ..agents.validator_agent import ValidatorAgent
from ..agents.reviewer_agent import ReviewerAgent
from ..schemas.agent_result import AgentResult


class SupervisorAgent:
    def __init__(self, settings, tools: Dict[str, Any]):
        self.model_factory = ModelFactory(settings)
        self.settings = settings
        # Provide settings to all agents
        tools["settings"] = settings
        self.context = ContextAgent(tools)
        self.coder = CoderAgent(tools)
        self.validator = ValidatorAgent(tools)
        self.reviewer = ReviewerAgent(tools)
        self.memory = tools.get("memory")
        self.observability = tools.get("observability")
        self.agent_metrics = tools.get("agent_metrics")
        self.provider_router = tools.get("provider_router")
        self.workspace_manager = tools.get("workspace_manager")
        self.patch_ledger = tools.get("patch_ledger")

    def _log_event(self, level: str, data: Dict[str, Any]) -> None:
        if self.observability:
            try:
                self.observability.log_event(level, data)
            except Exception:
                pass

    def handle_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        intent = task.get("intent", "chat")
        run_id = str(uuid.uuid4())
        start = time.time()

        if intent == "chat":
            return self._handle_chat(task, run_id, start)

        if intent in ("edit", "refactor", "generate"):
            return self._handle_edit(task, run_id, start)

        return {
            "agent": "supervisor",
            "task": task,
            "status": "unknown_intent",
            "error": f"Intent '{intent}' not recognized",
        }

    def _handle_chat(self, task: Dict[str, Any], run_id: str, start: float) -> Dict[str, Any]:
        response_text = None
        if self.provider_router:
            try:
                rendered = render_prompt("supervisor_chat", {"task": task.get("task")})
                content = rendered or task.get("task")
                if hasattr(self.provider_router, "call_chat"):
                    resp = self.provider_router.call_chat(
                        [{"role": "user", "content": content}],
                        model=self.model_factory.get_model_for_role("chat"),
                    )
                    response_text = str(resp) if resp else None
                elif hasattr(self.provider_router, "get"):
                    provider = self.provider_router.get()
                    if hasattr(provider, "chat"):
                        resp = provider.chat(
                            [{"role": "user", "content": content}],
                            model=self.model_factory.get_model_for_role("chat"),
                        )
                        response_text = str(resp) if resp else None
            except Exception as e:
                self._log_event("error", {"run_id": run_id, "error": str(e)})
                response_text = f"Chat failed: {e}"

        if not response_text:
            response_text = "Routed to chat service (no response)"

        result = AgentResult(
            agent="supervisor",
            task=task.get("task"),
            status="routed_to_chat",
            summary=response_text,
            next_action="chat",
        ).model_dump()

        end = time.time()
        self._record_run(run_id, start, end, result, intent="chat")
        return result

    def _handle_edit(self, task: Dict[str, Any], run_id: str, start: float) -> Dict[str, Any]:
        max_cycles = task.get("max_cycles", 3)
        cycle = 0
        patch = None
        validation = None
        review = None
        context_bundle = self.context.build_context(task)

        while cycle < max_cycles:
            cycle += 1
            task_with_run = dict(task)
            task_with_run["_run_id"] = run_id

            patch = self.coder.generate_patch(task_with_run, context_bundle)
            if isinstance(patch, dict):
                patch.setdefault("context_size", context_bundle.get("context_size", 0))
                patch.setdefault("tools_used", context_bundle.get("tools_used", []))

            validation = self.validator.validate_patch(patch)
            if isinstance(validation, dict):
                validation.setdefault("context_size", patch.get("context_size", 0))
                validation.setdefault("tools_used", patch.get("tools_used", []))

            review = self.reviewer.review(patch, validation)
            if isinstance(review, dict):
                review.setdefault("context_size", validation.get("context_size", 0))
                review.setdefault("tools_used", validation.get("tools_used", []))

            self._log_event("debug", {
                "run_id": run_id,
                "cycle": cycle,
                "review_approved": review.get("approved", False),
                "issues_count": len(review.get("issues", [])),
            })

            if review.get("approved"):
                break

            # If not approved but reviewer suggests retry, continue
            if not review.get("should_retry", True):
                break

            # Append feedback for next cycle
            feedback = review.get("issues", [])
            task.setdefault("review_feedback", []).append({"cycle": cycle, "issues": feedback})
            time.sleep(0.1)

        rel_files = self._get_relative_files(patch.get("files", []) if patch else [])

        result = AgentResult(
            agent="supervisor",
            task=task,
            status="completed" if review.get("approved") else "rejected",
            summary="Edit workflow completed" if review.get("approved") else "Edit workflow rejected after review",
            files_touched=rel_files,
            validation=validation,
            feedback=[review],
            next_action="approve_or_apply" if review.get("approved") else "reject",
        ).model_dump()

        # Enrich with metadata
        result["context_size"] = context_bundle.get("context_size", 0)
        all_tools = (context_bundle.get("tools_used", []) +
                     (patch.get("tools_used", []) if patch else []) +
                     (validation.get("tools_used", []) if validation else []) +
                     (review.get("tools_used", []) if review else []))
        result["tools_used"] = list(set(all_tools))
        if self.provider_router and hasattr(self.provider_router, "last_used_model"):
            result["model_used"] = self.provider_router.last_used_model
        else:
            result["model_used"] = self.model_factory.get_model_for_role("coder")

        end = time.time()
        self._record_run(run_id, start, end, result, intent=task.get("intent"))
        return result

    def _get_relative_files(self, files: List[str]) -> List[str]:
        ws = self.coder.tools.get("workspace_root") if hasattr(self.coder, "tools") else None
        if not ws:
            return files
        rel = []
        for f in files:
            try:
                if os.path.commonpath([ws, f]) == ws:
                    rel.append(os.path.relpath(f, ws))
                else:
                    rel.append(f)
            except Exception:
                rel.append(f)
        return rel

    def _record_run(self, run_id: str, start: float, end: float, result: Dict[str, Any], intent: str) -> None:
        duration = end - start
        record = {
            "run_id": run_id,
            "start": start,
            "end": end,
            "duration": duration,
            "intent": intent,
            "result": result,
        }
        if self.memory:
            try:
                self.memory.log_run(run_id, record)
            except Exception:
                pass
        self._log_event("info", {
            "run_id": run_id,
            "intent": intent,
            "duration": duration,
            "files_touched": result.get("files_touched", []),
            "files_count": len(result.get("files_touched", [])),
            "status": result.get("status"),
        })
        if self.agent_metrics:
            try:
                success = result.get("status") == "completed"
                self.agent_metrics.record("supervisor", duration, success)
            except Exception:
                pass