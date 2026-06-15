from typing import Dict, Any, Optional
from ..core.config import settings


class ChatService:
    def __init__(self, base_url: Optional[str] = None):
        if base_url:
            self.base_url = base_url.rstrip("/")
        else:
            # settings.OLLAMA_BASE_URL may be None in tests/environments; default to empty string
            self.base_url = (
                settings.OLLAMA_BASE_URL.rstrip("/")
                if getattr(settings, "OLLAMA_BASE_URL", None)
                else ""
            )

    def _try_endpoints(self):
        return [
            "/api/generate",
            "/v1/generate",
            "/chat",
            "/v1/chat/completions",
        ]

    def send_chat(
        self, role: str, messages: list, model: Optional[str] = None
    ) -> Dict[str, Any]:
        model = model or settings.CHAT_MODEL
        for ep in self._try_endpoints():
            url = f"{self.base_url}{ep}"
            try:
                payload = {"model": model, "messages": messages}
                try:
                    import requests
                except Exception:
                    return {"ok": False, "error": "requests unavailable"}
                r = requests.post(url, json=payload, timeout=15)
                if r.status_code == 200:
                    try:
                        return {"ok": True, "endpoint": ep, "response": r.json()}
                    except Exception:
                        return {"ok": True, "endpoint": ep, "text": r.text}
            except Exception:
                import logging

                logging.exception("ChatService: endpoint %s failed", url)
                continue
        return {"ok": False, "error": "no endpoints reachable"}

    def send_chat_stream(
        self, role: str, messages: list, model: Optional[str] = None
    ) -> str:
        """Get a text response for messages. If upstream streaming is unavailable,
        this method returns the full text which can be chunked by the caller.
        """
        res = self.send_chat(role, messages, model=model)
        if not res.get("ok"):
            return ""
        # Attempt to extract text from common response shapes
        payload = res.get("response") or {}
        # Ollama-like: {'text': '...'} or {'response': {'choices': [...]}}
        if isinstance(payload, dict):
            # direct text
            if "text" in payload and isinstance(payload["text"], str):
                return payload["text"]
            # OpenAI-like choices
            try:
                choices = payload.get("choices")
                if choices and isinstance(choices, list):
                    first = choices[0]
                    # message style
                    if isinstance(first, dict):
                        if "message" in first and isinstance(first["message"], dict):
                            return first["message"].get("content", "")
                        if "text" in first:
                            return first.get("text", "")
            except Exception:
                import logging

                logging.exception("ChatService: failed extracting choices from payload")
            # fallback to stringified json
            try:
                import json

                return json.dumps(payload)
            except Exception:
                return str(payload)
        # if payload is text already
        return str(payload)
