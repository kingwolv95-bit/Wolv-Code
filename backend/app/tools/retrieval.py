from typing import List, Tuple, Optional, Dict
from .embedding import EmbeddingStore
import os


class HybridRetriever:
    def __init__(
        self,
        embedding_store: EmbeddingStore,
        repo_root: str,
        symbol_indexer=None,
        dependency_manager=None,
    ):
        self.embedding_store = embedding_store
        self.repo_root = repo_root
        self.symbol_indexer = symbol_indexer
        self.dependency_manager = dependency_manager

    def keyword_search(self, q: str, top_k: int = 10) -> List[Tuple[str, float]]:
        # simple substring-based scoring
        results = []
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                if fn.endswith((".py", ".js", ".ts", ".md", ".json")):
                    p = os.path.join(root, fn)
                    try:
                        with open(p, "r", encoding="utf-8", errors="ignore") as f:
                            txt = f.read()
                        score = txt.lower().count(q.lower())
                        if score > 0:
                            results.append((p, float(score)))
                    except Exception:
                        import logging

                        logging.exception("Keyword search failed reading %s", p)
                        continue
        results.sort(key=lambda x: -x[1])
        return results[:top_k]

    def path_search(self, q: str, top_k: int = 10) -> List[Tuple[str, float]]:
        # match by path substring
        results = []
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                p = os.path.join(root, fn)
                rel = os.path.relpath(p, self.repo_root)
                if q.lower() in rel.lower():
                    results.append((p, 1.0))
        return results[:top_k]

    def symbol_search(self, q: str, top_k: int = 10) -> List[Tuple[str, float]]:
        # search function/class symbols using AST
        results = []
        try:
            from ..tools.ast_tools import extract_functions_and_classes

            for root, _dirs, files in os.walk(self.repo_root):
                for fn in files:
                    if not fn.endswith(".py"):
                        continue
                    p = os.path.join(root, fn)
                    try:
                        src = open(p, "r", encoding="utf-8", errors="ignore").read()
                        info = extract_functions_and_classes(src)
                        for f in info.get("functions", []):
                            if q.lower() in f.get("name", "").lower():
                                results.append((p, 1.0))
                        for c in info.get("classes", []):
                            if q.lower() in c.get("name", "").lower():
                                results.append((p, 1.0))
                    except Exception:
                        import logging

                        logging.exception("Symbol search failed parsing %s", p)
                        continue
        except Exception:
            return []
        # dedupe and return
        seen = {}
        out = []
        for p, s in results:
            if p not in seen:
                seen[p] = s
                out.append((p, s))
        return out[:top_k]

    def function_search(self, q: str, top_k: int = 10) -> List[Tuple[str, float]]:
        results = []
        try:
            from ..tools.ast_tools import extract_functions_and_classes

            for root, _dirs, files in os.walk(self.repo_root):
                for fn in files:
                    if not fn.endswith(".py"):
                        continue
                    p = os.path.join(root, fn)
                    try:
                        src = open(p, "r", encoding="utf-8", errors="ignore").read()
                        info = extract_functions_and_classes(src)
                        for f in info.get("functions", []):
                            if (
                                q.lower() in f.get("name", "").lower()
                                or q.lower() in (f.get("source") or "").lower()
                            ):
                                results.append((p, 1.0))
                    except Exception:
                        import logging

                        logging.exception("Function search failed parsing %s", p)
                        continue
        except Exception:
            return []
        seen = {}
        out = []
        for p, s in results:
            if p not in seen:
                seen[p] = s
                out.append((p, s))
        return out[:top_k]

    def class_search(self, q: str, top_k: int = 10) -> List[Tuple[str, float]]:
        results = []
        try:
            from ..tools.ast_tools import extract_functions_and_classes

            for root, _dirs, files in os.walk(self.repo_root):
                for fn in files:
                    if not fn.endswith(".py"):
                        continue
                    p = os.path.join(root, fn)
                    try:
                        src = open(p, "r", encoding="utf-8", errors="ignore").read()
                        info = extract_functions_and_classes(src)
                        for c in info.get("classes", []):
                            if (
                                q.lower() in c.get("name", "").lower()
                                or q.lower() in (c.get("source") or "").lower()
                            ):
                                results.append((p, 1.0))
                    except Exception:
                        import logging

                        logging.exception("Class search failed parsing %s", p)
                        continue
        except Exception:
            return []
        seen = {}
        out = []
        for p, s in results:
            if p not in seen:
                seen[p] = s
                out.append((p, s))
        return out[:top_k]

    def semantic_search(self, q: str, top_k: int = 10) -> List[Tuple[str, float]]:
        return self.embedding_store.query(q, top_k=top_k)

    def _normalize(self, items: List[Tuple[str, float]]) -> dict:
        """Return mapping path->normalized_score in 0..1"""
        if not items:
            return {}
        max_score = max([s for _, s in items])
        if max_score <= 0:
            return {p: 0.0 for p, _ in items}
        return {p: (s / max_score) for p, s in items}

    def query(
        self, q: str, top_k: int = 10, weights: Optional[dict] = None
    ) -> List[Tuple[str, float]]:
        # combine semantic, keyword, symbol and path results with tunable weights
        if weights is None:
            weights = {"semantic": 1.0, "keyword": 0.6, "symbol": 0.9, "path": 0.5}

        sem = self.semantic_search(q, top_k=top_k * 3)
        kw = self.keyword_search(q, top_k=top_k * 3)
        sym = self.symbol_search(q, top_k=top_k * 3)
        pth = self.path_search(q, top_k=top_k * 3)

        n_sem = self._normalize(sem)
        n_kw = self._normalize(kw)
        n_sym = self._normalize(sym)
        n_pth = self._normalize(pth)

        scores = {}
        for p, s in n_sem.items():
            scores[p] = scores.get(p, 0.0) + weights.get("semantic", 1.0) * s
        for p, s in n_kw.items():
            scores[p] = scores.get(p, 0.0) + weights.get("keyword", 0.6) * s
        for p, s in n_sym.items():
            scores[p] = scores.get(p, 0.0) + weights.get("symbol", 0.9) * s
        for p, s in n_pth.items():
            scores[p] = scores.get(p, 0.0) + weights.get("path", 0.5) * s

        # sort by combined score
        out = sorted(scores.items(), key=lambda x: -x[1])[:top_k]
        return out

    def query_with_explanations(
        self, q: str, top_k: int = 10, weights: Optional[dict] = None
    ) -> List[Dict]:
        """Return list of dicts {path, score, explanation: {semantic, keyword, symbol, path, dependency}}"""
        if weights is None:
            weights = {
                "semantic": 1.0,
                "keyword": 0.6,
                "symbol": 0.9,
                "path": 0.5,
                "dependency": 0.4,
            }

        # compute base signals
        sem = self.semantic_search(q, top_k=top_k * 3)
        kw = self.keyword_search(q, top_k=top_k * 3)
        sym = self.symbol_search(q, top_k=top_k * 3)
        pth = self.path_search(q, top_k=top_k * 3)

        n_sem = self._normalize(sem)
        n_kw = self._normalize(kw)
        n_sym = self._normalize(sym)
        n_pth = self._normalize(pth)

        candidates = set(
            list(n_sem.keys())
            + list(n_kw.keys())
            + list(n_sym.keys())
            + list(n_pth.keys())
        )
        results = []
        for p in candidates:
            s_sem = n_sem.get(p, 0.0)
            s_kw = n_kw.get(p, 0.0)
            s_sym = n_sym.get(p, 0.0)
            s_pth = n_pth.get(p, 0.0)
            dep = 0.0
            if self.dependency_manager:
                try:
                    # dependency_score expects relative path or node key; try relpath
                    rel = os.path.relpath(p, self.repo_root)
                    dep = float(self.dependency_manager.dependency_score(rel))
                except Exception:
                    import logging

                    logging.exception("Dependency manager failed for %s", p)
                    dep = 0.0
            # symbol indexer boost
            sym_idx = 0.0
            if self.symbol_indexer:
                try:
                    name = q.split()[0]
                    files = self.symbol_indexer.search_symbol(name)
                    rel = os.path.relpath(p, self.repo_root)
                    if rel in files:
                        sym_idx = 1.0
                except Exception:
                    import logging

                    logging.exception("Symbol indexer failed for %s", p)
                    sym_idx = 0.0

            total = (
                weights.get("semantic", 1.0) * s_sem
                + weights.get("keyword", 0.6) * s_kw
                + weights.get("symbol", 0.9) * (s_sym + sym_idx)
                + weights.get("path", 0.5) * s_pth
                + weights.get("dependency", 0.4) * dep
            )
            explanation = {
                "semantic": s_sem,
                "keyword": s_kw,
                "symbol": s_sym + sym_idx,
                "path": s_pth,
                "dependency": dep,
            }
            results.append({"path": p, "score": total, "explanation": explanation})

        results.sort(key=lambda x: -x["score"])
        return results[:top_k]
