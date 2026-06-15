import os
from typing import Dict, Any, List

from ..core.prompting import render_prompt


class ContextAgent:
    def __init__(self, tools: Dict[str, Any]):
        self.tools = tools
        self.retriever = tools.get("retriever")
        self.provider_router = tools.get("provider_router")
        self.settings = tools.get("settings")
        self.store = tools.get("sqlite_store") or tools.get("memory")
        repo_root = tools.get("workspace_root") or "."

        # Lazy init for optional services (same as before)
        try:
            from ..services.index_manager import IndexManager
            self.index_manager = IndexManager(
                repo_root,
                os.path.join(repo_root, ".index.json"),
                os.path.join(repo_root, ".embeddings.json"),
            )
        except Exception:
            self.index_manager = None
        try:
            from ..services.symbol_indexer import SymbolIndexer
            self.symbol_indexer = SymbolIndexer(repo_root, self.store)
        except Exception:
            self.symbol_indexer = None
        try:
            from ..services.dependency_manager import DependencyManager
            self.dependency_manager = DependencyManager(
                repo_root, os.path.join(repo_root, "graphs", "project.gpickle")
            )
        except Exception:
            self.dependency_manager = None
        try:
            from ..services.context_bundler import ContextBundler
            self.bundler = ContextBundler(repo_root)
        except Exception:
            self.bundler = None

    def _call_llm(self, prompt: str) -> str:
        if self.provider_router:
            try:
                if hasattr(self.provider_router, "call_chat"):
                    resp = self.provider_router.call_chat(
                        [{"role": "user", "content": prompt}],
                        model=self.settings.CHAT_MODEL if self.settings else None
                    )
                    return resp if isinstance(resp, str) else str(resp)
                elif hasattr(self.provider_router, "get"):
                    provider = self.provider_router.get()
                    if hasattr(provider, "chat"):
                        resp = provider.chat(
                            [{"role": "user", "content": prompt}],
                            model=self.settings.CHAT_MODEL if self.settings else None
                        )
                        return resp if isinstance(resp, str) else str(resp)
            except Exception as e:
                print(f"[ContextAgent] LLM call failed: {e}")
        return ""

    def _prioritize_files_with_llm(self, task: str, files: List[str], symbols: Dict) -> List[str]:
        """Use LLM to reorder files by relevance to the task."""
        if not files or not self.provider_router:
            return files
        prompt = f"""
Task: {task}
Candidate files: {', '.join(files[:20])}
Please select and order the 5 most relevant files for this task. Return only a JSON list of filenames.
"""
        response = self._call_llm(prompt)
        import json
        try:
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0]
            selected = json.loads(response.strip())
            if isinstance(selected, list):
                # Keep only those that exist in original list
                return [f for f in selected if f in files][:10]
        except Exception:
            pass
        return files[:10]

    def build_context(self, task: Dict[str, Any]) -> Dict[str, Any]:
        query = task.get("query") or task.get("task") or ""
        files = []
        explanations = []

        if self.retriever:
            try:
                if hasattr(self.retriever, "query_with_explanations"):
                    results = self.retriever.query_with_explanations(query, top_k=20)
                    for r in results:
                        if isinstance(r, dict):
                            files.append(r.get("path") or r.get("file"))
                            explanations.append(r.get("explanation", ""))
                        else:
                            files.append(r)
                else:
                    results = self.retriever.query(query, top_k=20)
                    files = [r if isinstance(r, str) else r.get("path") or r.get("file") for r in results]
            except Exception as e:
                print(f"[ContextAgent] Retrieval failed: {e}")

        # Use LLM to prioritize files
        if self.provider_router and files:
            files = self._prioritize_files_with_llm(query, files, {})

        # Load symbols and bundles for top files
        symbols = {}
        bundles = []
        for file_path in files[:10]:
            if not file_path or not os.path.exists(file_path):
                continue
            if self.symbol_indexer:
                try:
                    rel_path = os.path.relpath(file_path, self.index_manager.repo_root) if self.index_manager else file_path
                    symbols[file_path] = self.symbol_indexer.get_symbols(rel_path)
                except Exception:
                    symbols[file_path] = {}
            if self.bundler:
                try:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as fh:
                        src = fh.read()
                    bundles.append(self.bundler.file_bundle(file_path, src))
                except Exception:
                    pass

        # Optionally, ask LLM to generate a concise summary of the context
        summary = ""
        if self.provider_router and bundles:
            summary_prompt = f"Summarize the following code snippets in the context of the task '{query}':\n\n" + "\n".join([b.get("content", "")[:500] for b in bundles[:3]])
            summary = self._call_llm(summary_prompt)

        rendered = render_prompt("context_bundle", {"query": query, "files": files})

        ctx = {
            "query": query,
            "files": files[:10],
            "explanations": explanations,
            "rendered": rendered,
            "symbols": symbols,
            "bundles": bundles,
            "llm_summary": summary,
            "context_size": len(files[:10]),
            "tools_used": ["retriever"] if self.retriever else [],
        }
        return ctx