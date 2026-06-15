from typing import List
from .summarizer import ProjectSummarizer


class RepoCompressor:
    def __init__(self, repo_root: str):
        self.repo_root = repo_root
        self.summarizer = ProjectSummarizer(repo_root)

    def compress_for_query(self, files: List[str]) -> str:
        # simple compressor: concatenate file summaries
        parts = []
        for f in files:
            try:
                with open(f, "r", encoding="utf-8", errors="ignore") as fh:
                    src = fh.read()
                # naive summarize: first 40 lines
                lines = src.splitlines()
                snippet = "\n".join(lines[:40])
                parts.append(f"# File: {f}\n{snippet}\n")
            except Exception:
                continue
        return "\n\n".join(parts)

    def compress_top_files(self, retriever, q: str, top_k: int = 5) -> str:
        # get top files from retriever and compress
        res = retriever.query(q, top_k=top_k)
        files = [r[0] for r in res]
        return self.compress_for_query(files)
