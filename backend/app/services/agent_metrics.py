import json
import os


class AgentMetricsStore:
    def __init__(self, store):
        self.store = store

    def _key(self, agent: str) -> str:
        return f"metrics:agent:{agent}"

    def record(self, agent: str, duration: float, success: bool):
        k = self._key(agent)
        raw = self.store.get(k)
        data = {"agent": agent, "calls": 0, "failures": 0, "total_duration": 0.0}
        if raw:
            try:
                data.update(json.loads(raw))
            except Exception:
                import logging

                logging.exception("Failed to parse existing agent metrics")
        data["calls"] = data.get("calls", 0) + 1
        data["total_duration"] = data.get("total_duration", 0.0) + float(duration)
        if not success:
            data["failures"] = data.get("failures", 0) + 1
        self.store.set(k, json.dumps(data))
        # write a lightweight trace to disk for test-time inspection
        try:
            ddir = os.path.join("data", "meta")
            os.makedirs(ddir, exist_ok=True)
            with open(
                os.path.join(ddir, "agent_metrics.log"), "a", encoding="utf-8"
            ) as fh:
                fh.write(
                    json.dumps(
                        {
                            "key": k,
                            "calls": data["calls"],
                            "failures": data["failures"],
                            "duration": data["total_duration"],
                        }
                    )
                    + "\n"
                )
        except Exception:
            import logging

            logging.exception("Failed writing agent metrics log")

    def get(self, agent: str):
        k = self._key(agent)
        raw = self.store.get(k)
        if not raw:
            return {"agent": agent, "calls": 0}
        try:
            return json.loads(raw)
        except Exception:
            import logging

            logging.exception("Failed parsing agent metrics")
            return {"agent": agent, "calls": 0}

    def list_all(self):
        keys = [k for k in self.store.list_keys() if k.startswith("metrics:agent:")]
        out = []
        for k in keys:
            try:
                v = self.store.get(k)
                out.append(json.loads(v))
            except Exception:
                import logging

                logging.exception("Failed reading metrics key %s", k)
                continue
        return out
