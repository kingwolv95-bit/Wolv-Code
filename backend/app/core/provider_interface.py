from typing import Dict, Any, Optional, AsyncIterator
import json
from typing import Dict, Any, Optional, List

class ProviderInterface:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url

    def chat(self, messages: list, model: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        raise NotImplementedError()

    async def stream_chat(self, messages: list, model: Optional[str] = None, **kwargs) -> AsyncIterator[str]:
        """Optional streaming interface."""
        raise NotImplementedError()

    def embed(self, texts: list, model: Optional[str] = None) -> list:
        raise NotImplementedError()

    def list_models(self) -> list:
        raise NotImplementedError()


class OllamaProvider(ProviderInterface):
    def __init__(self, base_url: str):
        super().__init__(base_url)
        import requests
        self._session = requests.Session()

    def chat(self, messages: list, model: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        url = self.base_url.rstrip("/") + "/api/chat"
        payload = {"model": model, "messages": messages, "stream": False}
        resp = self._session.post(url, json=payload, timeout=kwargs.get("timeout", 60))
        resp.raise_for_status()
        return resp.json()

    async def stream_chat(self, messages: list, model: Optional[str] = None, **kwargs):
        import aiohttp
        url = self.base_url.rstrip("/") + "/api/chat"
        payload = {"model": model, "messages": messages, "stream": True}
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload) as resp:
                async for line in resp.content:
                    if line:
                        try:
                            chunk = json.loads(line.decode())
                            if "message" in chunk:
                                yield chunk["message"]["content"]
                        except Exception:
                            continue