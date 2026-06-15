import os
import hashlib
from .knowledge_graph import KnowledgeGraphService


class RepoInsights:
    def __init__(self, repo_root: str):
        self.repo_root = repo_root
        self.kg = KnowledgeGraphService(repo_root)

    def build_graph(self):
        return self.kg.build()

    def dead_code(self):
        # find functions that are not called
        g = self.kg.graph
        dead = []
        for n, d in g.nodes(data=True):
            if d.get("type") == "function":
                # if no incoming 'calls' edges
                incoming = [
                    (u, v, dt)
                    for u, v, dt in g.in_edges(n, data=True)
                    if dt.get("type") == "calls"
                ]
                if not incoming:
                    dead.append(n)
        return {"dead_functions": dead, "count": len(dead)}

    def duplicate_code(self):
        # naive duplicate detection by hashing file contents
        hashes = {}
        dups = []
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                if not fn.endswith(".py"):
                    continue
                p = os.path.join(root, fn)
                try:
                    data = open(p, "rb").read()
                    h = hashlib.sha256(data).hexdigest()
                    if h in hashes:
                        dups.append({"file": p, "duplicate_of": hashes[h]})
                    else:
                        hashes[h] = p
                except Exception:
                    continue
        return {"duplicates": dups, "count": len(dups)}

    def complexity_scores(self):
        # simple metrics: function length
        scores = []
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                if not fn.endswith(".py"):
                    continue
                p = os.path.join(root, fn)
                try:
                    src = open(p, "r", encoding="utf-8", errors="ignore").read()
                    lines = src.splitlines()
                    scores.append({"file": p, "lines": len(lines)})
                except Exception:
                    continue
        avg = sum([s["lines"] for s in scores]) / max(1, len(scores))
        return {"file_counts": len(scores), "avg_lines": avg, "files": scores}

    def maintainability(self):
        # combine heuristics
        dup = self.duplicate_code()
        comp = self.complexity_scores()
        score = (
            100
            - min(50, comp.get("avg_lines", 0) / 10)
            - min(30, dup.get("count", 0) * 5)
        )
        return {
            "score": max(0, int(score)),
            "details": {
                "duplicates": dup.get("count"),
                "avg_lines": comp.get("avg_lines"),
            },
        }
