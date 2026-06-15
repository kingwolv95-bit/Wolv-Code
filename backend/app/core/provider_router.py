import os
import time
import random
import requests
from typing import Dict, Any, Optional


class BaseProvider:
    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def chat(self, messages, model=None):
        raise NotImplementedError()

    def embed(self, texts, model=None):
        raise NotImplementedError()


class OllamaProvider(BaseProvider):
    def __init__(self, base_url: str):
        super().__init__({"base_url": base_url})
        self.base = base_url.rstrip("/")

    def chat(self, messages, model=None):
        try:
            r = requests.post(
                self.base + "/api/chat",
                json={"messages": messages, "model": model},
                timeout=30,
            )
            r.raise_for_status()
            return r.json()
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def embed(self, texts, model=None):
        try:
            r = requests.post(
                self.base + "/embeddings",
                json={"texts": texts, "model": model},
                timeout=30,
            )
            r.raise_for_status()
            return r.json().get("vectors", [])
        except Exception:
            return []


class OpenAIProvider(BaseProvider):
    def __init__(self, api_key: str):
        super().__init__({"api_key": api_key})
        self.api_key = api_key
        self.base = "https://api.openai.com/v1"

    def chat(self, messages, model=None):
        try:
            headers = {"Authorization": f"Bearer {self.api_key}"}
            r = requests.post(
                self.base + "/chat/completions",
                json={"model": model, "messages": messages},
                headers=headers,
                timeout=30,
            )
            r.raise_for_status()
            return r.json()
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def embed(self, texts, model=None):
        try:
            headers = {"Authorization": f"Bearer {self.api_key}"}
            r = requests.post(
                self.base + "/embeddings",
                json={"model": model, "input": texts},
                headers=headers,
                timeout=30,
            )
            r.raise_for_status()
            data = r.json()
            return [d.get("embedding") for d in data.get("data", [])]
        except Exception:
            return []


class ProviderRouter:
    def __init__(self, settings):
        self.settings = settings
        self.providers = {}
        self.health_manager = None
        # init available providers
        ollama = getattr(settings, "OLLAMA_BASE_URL", None)
        if ollama:
            self.providers["ollama"] = OllamaProvider(ollama)
        openai_key = os.environ.get("OPENAI_API_KEY")
        if openai_key:
            self.providers["openai"] = OpenAIProvider(openai_key)

    def get(self, name: Optional[str] = None):
        if name and name in self.providers:
            return self.providers[name]
        # prefer healthy providers
        # try providers in order but skip ones marked unhealthy in quick check
        for k in ["ollama", "openai"]:
            if k in self.providers:
                return self.providers[k]
        return None

    def set_health_manager(self, hm):
        self.health_manager = hm

    def _record(self, name: str, latency: float, ok: bool):
        if self.health_manager:
            try:
                self.health_manager.record_ping(name, latency, ok)
            except Exception:
                pass

    def call_chat(
        self,
        messages,
        model=None,
        preferred: Optional[str] = None,
        max_retries: int = 2,
        per_call_timeout: int = 30,
    ):
        # try preferred provider first, then fall back to others
        order = []
        if preferred and preferred in self.providers:
            order.append(preferred)
        for k in ["ollama", "openai"]:
            if k not in order and k in self.providers:
                order.append(k)

        last_err = None
        for prov_name in order:
            prov = self.providers.get(prov_name)
            attempt = 0
            while attempt <= max_retries:
                attempt += 1
                start = time.time()
                try:
                    res = prov.chat(messages, model=model)
                    latency = time.time() - start
                    ok = not (isinstance(res, dict) and res.get("ok") is False)
                    self._record(prov_name, latency, ok)
                    if ok:
                        return res
                    last_err = res
                except Exception as e:
                    latency = time.time() - start
                    self._record(prov_name, latency, False)
                    last_err = {"ok": False, "error": str(e)}
                # backoff jitter
                backoff = min(2**attempt, 8) + random.random() * 0.5
                time.sleep(backoff)
        return last_err or {"ok": False, "error": "no_provider_available"}

    def call_embed(
        self, texts, model=None, preferred: Optional[str] = None, max_retries: int = 1
    ):
        order = []
        if preferred and preferred in self.providers:
            order.append(preferred)
        for k in ["ollama", "openai"]:
            if k not in order and k in self.providers:
                order.append(k)

        last = []
        for prov_name in order:
            prov = self.providers.get(prov_name)
            attempt = 0
            while attempt <= max_retries:
                attempt += 1
                start = time.time()
                try:
                    res = prov.embed(texts, model=model)
                    latency = time.time() - start
                    ok = bool(res)
                    self._record(prov_name, latency, ok)
                    if ok:
                        return res
                except Exception:
                    latency = time.time() - start
                    self._record(prov_name, latency, False)
                time.sleep(min(2**attempt, 4))
        return last
