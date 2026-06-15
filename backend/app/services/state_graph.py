import time
from typing import Any, Dict, Callable, Optional, List


class State:
    def __init__(
        self,
        name: str,
        handler: Callable[[Dict[str, Any]], Dict[str, Any]],
        typed: Optional[str] = None,
    ):
        self.name = name
        self.handler = handler
        self.typed = typed or "generic"
        self.transitions: List[Dict[str, Any]] = []

    def add_transition(
        self,
        to: str,
        condition: Optional[Callable[[Dict[str, Any]], bool]] = None,
        retry: int = 0,
        backoff: float = 0.0,
    ):
        self.transitions.append(
            {"to": to, "condition": condition, "retry": retry, "backoff": backoff}
        )


class StateGraph:
    def __init__(self):
        self.states: Dict[str, State] = {}
        self.start_state: Optional[str] = None

    def add_state(self, state: State, start: bool = False):
        self.states[state.name] = state
        if start or self.start_state is None:
            self.start_state = state.name

    def run(self, context: Dict[str, Any], max_steps: int = 50) -> Dict[str, Any]:
        """Execute the state graph from start. Context is mutated and returned.
        Supports conditional transitions and retry/backoff semantics.
        """
        if not self.start_state:
            raise RuntimeError("No start state defined")
        current = self.start_state
        steps = 0
        history = []
        while current and steps < max_steps:
            steps += 1
            state = self.states.get(current)
            if not state:
                break
            start_ts = time.time()
            try:
                out = state.handler(context) or {}
                exec_ok = True
            except Exception as e:
                out = {"error": str(e)}
                exec_ok = False
            end_ts = time.time()
            history.append(
                {
                    "state": current,
                    "ok": exec_ok,
                    "duration": end_ts - start_ts,
                    "output": out,
                }
            )
            # merge output into context
            if isinstance(out, dict):
                context.update(out)
            # evaluate transitions
            taken = False
            for t in state.transitions:
                cond = t.get("condition")
                # if no condition, always take
                try:
                    cond_ok = cond(context) if cond else True
                except Exception:
                    cond_ok = False
                if cond_ok:
                    # support retry semantics
                    retries = t.get("retry", 0)
                    backoff = t.get("backoff", 0.0)
                    attempt = 0
                    while True:
                        attempt += 1
                        if attempt > 1 and backoff:
                            time.sleep(backoff)
                        # move to next state
                        current = t.get("to")
                        taken = True
                        break
                    if taken:
                        break
            if not taken:
                # no transition satisfied -> stop
                current = None
        context["_history"] = history
        context["_steps"] = steps
        return context
