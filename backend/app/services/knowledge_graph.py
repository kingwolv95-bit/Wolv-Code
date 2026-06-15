import os
import json
import ast
from typing import Dict, Any, List
import networkx as nx


class KnowledgeGraphService:
    def __init__(self, repo_path: str, gpickle_path: str = None):
        self.repo_path = repo_path
        self.gpickle_path = gpickle_path
        self.graph = nx.DiGraph()

    def build(self) -> Dict[str, Any]:
        # scan repository for python files and populate graph
        for root, _dirs, files in os.walk(self.repo_path):
            for fn in files:
                if not fn.endswith(".py"):
                    continue
                path = os.path.join(root, fn)
                rel = os.path.relpath(path, self.repo_path)
                try:
                    src = open(path, "r", encoding="utf-8").read()
                except Exception:
                    continue
                self.graph.add_node(rel, type="file", path=rel)
                try:
                    tree = ast.parse(src)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            name = node.name
                            self.graph.add_node(name, type="symbol", name=name)
                            self.graph.add_edge(rel, name, type="defines")
                        elif isinstance(node, ast.ClassDef):
                            name = node.name
                            self.graph.add_node(name, type="class", name=name)
                            self.graph.add_edge(rel, name, type="defines")
                        elif isinstance(node, ast.Import):
                            for n in node.names:
                                self.graph.add_edge(rel, n.name, type="imports")
                        elif isinstance(node, ast.ImportFrom):
                            mod = node.module or ""
                            for n in node.names:
                                self.graph.add_edge(
                                    rel, f"{mod}.{n.name}", type="imports"
                                )
                        elif isinstance(node, ast.Call):
                            fn = None
                            if isinstance(node.func, ast.Name):
                                fn = node.func.id
                            elif isinstance(node.func, ast.Attribute):
                                fn = node.func.attr
                            if fn:
                                self.graph.add_node(fn, type="symbol", name=fn)
                                self.graph.add_edge(rel, fn, type="calls")
                except Exception:
                    continue
        return self.summary()

    def list_files(self) -> List[str]:
        return [n for n, d in self.graph.nodes(data=True) if d.get("type") == "file"]

    def list_functions(self) -> List[str]:
        return [
            d.get("name")
            for n, d in self.graph.nodes(data=True)
            if d.get("type") == "symbol"
        ]

    def list_classes(self) -> List[str]:
        return [
            d.get("name")
            for n, d in self.graph.nodes(data=True)
            if d.get("type") == "class"
        ]

    def list_dependencies(self) -> List[Dict[str, Any]]:
        deps = []
        for u, v, d in self.graph.edges(data=True):
            if d.get("type") == "imports":
                deps.append({"file": u, "import": v})
        return deps

    def query(self, q: str, top_k: int = 10) -> List[Dict[str, Any]]:
        if not q:
            return []
        ql = q.lower()
        results = []
        for n, d in self.graph.nodes(data=True):
            name = d.get("name") or n
            score = 0
            if ql == str(n).lower() or ql == str(name).lower():
                score = 100
            elif ql in str(n).lower() or ql in str(name).lower():
                score = 50
            if score:
                results.append(
                    {"id": n, "type": d.get("type"), "name": name, "score": score}
                )
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def relations_by_symbol(self, identifier: str) -> Dict[str, Any]:
        if not identifier:
            return {"ok": False, "error": "identifier required"}
        ins = []
        outs = []
        for u, v, d in self.graph.edges(data=True):
            if v == identifier:
                ins.append({"from": u, "type": d.get("type")})
            if u == identifier:
                outs.append({"to": v, "type": d.get("type")})
        return {"id": identifier, "inbound": ins, "outbound": outs}

    def relations_by_file(self, identifier: str) -> Dict[str, Any]:
        if not identifier:
            return {"ok": False, "error": "identifier required"}
        nodes = []
        edges = []
        for n, d in self.graph.nodes(data=True):
            if n == identifier or (
                isinstance(d.get("path"), str) and d.get("path") == identifier
            ):
                nodes.append({"id": n, **d})
        for u, v, d in self.graph.edges(data=True):
            if u == identifier or v == identifier:
                edges.append({"source": u, "target": v, **d})
        return {"file": identifier, "nodes": nodes, "edges": edges}

    def relations_by_module(self, identifier: str) -> Dict[str, Any]:
        if not identifier:
            return {"ok": False, "error": "identifier required"}
        nodes = []
        edges = []
        for n, d in self.graph.nodes(data=True):
            if d.get("type") == "file" and str(n).startswith(identifier):
                nodes.append({"id": n, **d})
        for u, v, d in self.graph.edges(data=True):
            if str(u).startswith(identifier) or str(v).startswith(identifier):
                edges.append({"source": u, "target": v, **d})
        return {"module": identifier, "nodes": nodes, "edges": edges}

    def relations_by_repo(self) -> Dict[str, Any]:
        # return a high-level view of import relations across the repo
        imports = []
        for u, v, d in self.graph.edges(data=True):
            if d.get("type") == "imports":
                imports.append({"from": u, "to": v})
        return {
            "imports": imports,
            "node_count": self.graph.number_of_nodes(),
            "edge_count": self.graph.number_of_edges(),
        }

    def summary(self) -> Dict[str, Any]:
        nodes = []
        edges = []
        for n, d in self.graph.nodes(data=True):
            nodes.append({"id": n, **d})
        for u, v, d in self.graph.edges(data=True):
            edges.append({"source": u, "target": v, **d})
        return {
            "nodes": nodes,
            "edges": edges,
            "node_count": self.graph.number_of_nodes(),
            "edge_count": self.graph.number_of_edges(),
        }

    def save(self, out_path: str):
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        data = self.summary()
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return out_path
