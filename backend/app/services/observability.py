import time
import json
import uuid
from typing import Dict, Any


class Observability:
    def __init__(self, store):
        self.store = store

    def log_event(self, level: str, event: Dict[str, Any]):
        eid = str(uuid.uuid4())
        ts = time.time()
        payload = json.dumps(event)
        try:
            self.store.add_log(eid, ts, level, payload)
        except Exception:
            pass

    def recent(self, limit: int = 100):
        rows = self.store.list_logs(limit=limit)
        out = []
        for id, ts, level, payload in rows:
            try:
                out.append(
                    {"id": id, "ts": ts, "level": level, "event": json.loads(payload)}
                )
            except Exception:
                out.append({"id": id, "ts": ts, "level": level, "event": payload})
        return out

    def aggregate_metrics(self, limit: int = 1000):
        # Aggregate run records saved in the store (keys like run:<id>) to produce simple metrics
        metrics = {
            "total_runs": 0,
            "avg_duration": 0.0,
            "runs_by_intent": {},
            "runs_by_agent": {},
            "avg_files_changed": 0.0,
            "validation_ok_rate": None,
        }
        try:
            keys = self.store.list_keys("run:")
            total = 0
            dur_sum = 0.0
            files_sum = 0
            validation_ok = 0
            validation_count = 0
            runs_by_intent = {}
            runs_by_agent = {}
            import json as _json

            for k in keys:
                v = self.store.get(k)
                if not v:
                    continue
                try:
                    rec = _json.loads(v)
                except Exception:
                    continue
                total += 1
                # duration may be in top-level or under result
                d = (
                    rec.get("duration") or rec.get("result", {}).get("duration")
                    if isinstance(rec, dict)
                    else None
                )
                if isinstance(d, (int, float)):
                    dur_sum += float(d)
                # intent
                intent = (
                    rec.get("type")
                    or rec.get("result", {}).get("task", {}).get("intent")
                    if isinstance(rec, dict)
                    else None
                )
                if intent:
                    runs_by_intent[intent] = runs_by_intent.get(intent, 0) + 1
                # agent
                agent = (
                    rec.get("result", {}).get("agent")
                    if isinstance(rec, dict)
                    else None
                )
                if agent:
                    runs_by_agent[agent] = runs_by_agent.get(agent, 0) + 1
                # files changed
                files = None
                if isinstance(rec, dict):
                    files = (
                        rec.get("result", {}).get("files_touched")
                        or rec.get("files")
                        or rec.get("result", {}).get("files")
                    )
                if isinstance(files, list):
                    files_sum += len(files)
                # validation
                if isinstance(rec, dict):
                    ok = None
                    if "result" in rec and isinstance(rec["result"], dict):
                        ok = (
                            rec["result"].get("validation", {}).get("ok")
                            if isinstance(rec["result"].get("validation"), dict)
                            else None
                        )
                    if ok is None and isinstance(rec.get("result"), dict):
                        ok = rec["result"].get("validation_ok")
                    if ok is not None:
                        validation_count += 1
                        if ok:
                            validation_ok += 1

            metrics["total_runs"] = total
            metrics["avg_duration"] = (dur_sum / total) if total else 0.0
            metrics["runs_by_intent"] = runs_by_intent
            metrics["runs_by_agent"] = runs_by_agent
            metrics["avg_files_changed"] = (files_sum / total) if total else 0.0
            metrics["validation_ok_rate"] = (
                (validation_ok / validation_count) if validation_count else None
            )
        except Exception:
            pass
        return metrics
