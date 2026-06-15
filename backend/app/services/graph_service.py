import os
import networkx as nx
import ast


class GraphService:
    def __init__(self, repo_root: str, graph_path: str):
        self.repo_root = repo_root
        self.graph_path = graph_path
        os.makedirs(os.path.dirname(graph_path), exist_ok=True)
        self.graph = nx.DiGraph()

    def build_graph(self):
        # Build a richer graph with file, function, and class nodes plus import and call edges
        for root, _dirs, files in os.walk(self.repo_root):
            for fn in files:
                if not fn.endswith((".py", ".js", ".ts")):
                    continue
                p = os.path.join(root, fn)
                rel = os.path.relpath(p, self.repo_root)
                file_node = f"file:{rel}"
                self.graph.add_node(file_node, type="file", path=rel)
                if fn.endswith(".py"):
                    try:
                        with open(p, "r", encoding="utf-8", errors="ignore") as f:
                            src = f.read()
                        tree = ast.parse(src)
                        # collect function and class defs
                        for node in ast.walk(tree):
                            if isinstance(node, ast.FunctionDef):
                                fn_node = f"func:{rel}::{node.name}"
                                self.graph.add_node(
                                    fn_node,
                                    type="function",
                                    name=node.name,
                                    lineno=getattr(node, "lineno", None),
                                )
                                self.graph.add_edge(file_node, fn_node)
                            if isinstance(node, ast.ClassDef):
                                cn_node = f"class:{rel}::{node.name}"
                                self.graph.add_node(
                                    cn_node,
                                    type="class",
                                    name=node.name,
                                    lineno=getattr(node, "lineno", None),
                                )
                                self.graph.add_edge(file_node, cn_node)

                        # detect calls inside functions
                        for node in ast.walk(tree):
                            if isinstance(node, ast.Call):
                                try:
                                    func = node.func
                                    if isinstance(func, ast.Attribute):
                                        name = func.attr
                                    elif isinstance(func, ast.Name):
                                        name = func.id
                                    else:
                                        continue
                                    # create a call edge from nearest function parent to target name
                                    parent = self._find_parent_function(node)
                                    if parent:
                                        src_node = f"func:{rel}::{parent.name}"
                                        # target node may not be fully qualified; add symbolic node
                                        tgt_node = f"symbol::{name}"
                                        self.graph.add_node(
                                            tgt_node, type="symbol", name=name
                                        )
                                        self.graph.add_edge(src_node, tgt_node)
                                except Exception:
                                    continue
                        # detect imports
                        for node in ast.walk(tree):
                            if isinstance(node, ast.Import):
                                for alias in node.names:
                                    mod = alias.name.split(".")[0]
                                    tgt = f"module:{mod}"
                                    self.graph.add_node(tgt, type="module", name=mod)
                                    self.graph.add_edge(file_node, tgt)
                            if isinstance(node, ast.ImportFrom):
                                mod = (node.module or "").split(".")[0]
                                if mod:
                                    tgt = f"module:{mod}"
                                    self.graph.add_node(tgt, type="module", name=mod)
                                    self.graph.add_edge(file_node, tgt)
                    except Exception:
                        continue

        try:
            nx.write_gpickle(self.graph, self.graph_path)
        except AttributeError:
            import pickle

            with open(self.graph_path, "wb") as fh:
                pickle.dump(self.graph, fh)
        return {
            "nodes": self.graph.number_of_nodes(),
            "edges": self.graph.number_of_edges(),
        }

    def _find_parent_function(self, node):
        # walk up AST parents - ast doesn't provide parents, so we fallback to None
        # This helper exists for future improvements where parent links are set.
        return None

    def load_graph(self):
        # load persisted graph if available, otherwise return in-memory graph
        if os.path.exists(self.graph_path):
            try:
                g = nx.read_gpickle(self.graph_path)
                return g
            except Exception:
                import pickle

                try:
                    with open(self.graph_path, "rb") as fh:
                        return pickle.load(fh)
                except Exception:
                    return self.graph
        return self.graph
