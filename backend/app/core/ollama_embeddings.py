import requests
from typing import List


class OllamaEmbeddingClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def embed(self, texts: List[str]) -> List[List[float]]:
        # Ollama may expose embeddings at /embeddings or /api/embeddings; try both
        endpoints = ["/embeddings", "/api/embeddings", "/v1/embeddings"]
        last_err = None
        for ep in endpoints:
            try:
                r = requests.post(self.base_url + ep, json={"texts": texts}, timeout=30)
                if r.status_code == 200:
                    data = r.json()
                    # normalized shape may vary; try keys
                    if isinstance(data, dict) and "vectors" in data:
                        return data.get("vectors", [])
                    if isinstance(data, dict) and "data" in data:
                        return data.get("data", [])
                    # fallback assume list
                    return data
            except Exception as e:
                last_err = e
                continue
        # if all failed raise last error
        if last_err:
            raise last_err
        return []