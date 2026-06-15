import os
import requests
from typing import Any, Dict, Optional
from .config import settings


class ProviderFactory:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or settings.OLLAMA_BASE_URL

    def ping(self) -> Dict[str, Any]:
        # Try multiple common endpoints for Ollama-like APIs
        candidates = [
            "/api/models",
            "/v1/models",
            "/models",
            "/api/list_models",
        ]
        for c in candidates:
            try:
                r = requests.get(self.base_url.rstrip("/") + c, timeout=2)
                if r.status_code == 200:
                    return {"ok": True, "endpoint": c, "data": r.json()}
            except Exception:
                continue
        # not fatal: report unreachable
        return {"ok": False, "error": "no model endpoint reached"}


class ModelFactory:
    def __init__(self, settings):
        self.settings = settings

    def get_model_for_role(self, role: str) -> str:
        # allow overrides from data/models.json
        try:
            cfg_path = os.path.join(self.settings.DATA_PATH, "models.json")
            if os.path.exists(cfg_path):
                import json

                cfg = json.loads(open(cfg_path, "r", encoding="utf-8").read() or "{}")
                if role in cfg:
                    return cfg[role]
        except Exception:
            pass
        mapping = {
            "supervisor": self.settings.SUPERVISOR_MODEL,
            "chat": self.settings.CHAT_MODEL,
            "coder": self.settings.CODER_MODEL,
            "reviewer": self.settings.REVIEWER_MODEL,
            "validator": self.settings.VALIDATOR_MODEL,
        }
        return mapping.get(role, self.settings.CHAT_MODEL)
