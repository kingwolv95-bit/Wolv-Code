import time
import json


class ProviderHealthManager:
    def __init__(self, store):
        self.store = store

    def _key(self, name: str) -> str:
        return f"prov:{name}"

    def record_ping(self, name: str, latency: float, ok: bool):
        k = self._key(name)
        raw = self.store.get(k)
        data = {
            "name": name,
            "last_ping": time.time(),
            "latency": latency,
            "ok": ok,
            "failures": 0,
            "pings": 0,
        }
        if raw:
            try:
                prev = json.loads(raw)
                data["failures"] = prev.get("failures", 0)
                data["pings"] = prev.get("pings", 0)
            except Exception:
                pass
        data["pings"] = data.get("pings", 0) + 1
        if not ok:
            data["failures"] = data.get("failures", 0) + 1
        self.store.set(k, json.dumps(data))

    def get_status(self, name: str):
        k = self._key(name)
        raw = self.store.get(k)
        if not raw:
            return {"name": name, "ok": None}
        try:
            return json.loads(raw)
        except Exception:
            return {"name": name, "ok": None}

    def list_status(self):
        keys = [k for k in self.store.list_keys() if k.startswith("prov:")]
        out = []
        for k in keys:
            try:
                v = self.store.get(k)
                out.append(json.loads(v))
            except Exception:
                continue
        return out
