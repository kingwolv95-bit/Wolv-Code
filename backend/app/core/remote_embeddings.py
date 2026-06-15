import requests
from typing import List


class NomicEmbeddingClient:
    def __init__(self, api_url: str):
        self.api_url = api_url.rstrip("/")

    def embed(self, texts: List[str]) -> List[List[float]]:
        # Example wrapper for a hypothetical nomic embedding endpoint
        # This is optional and requires a running nomic service or API key.
        r = requests.post(f"{self.api_url}/embed", json={"texts": texts}, timeout=30)
        r.raise_for_status()
        return r.json().get("vectors", [])