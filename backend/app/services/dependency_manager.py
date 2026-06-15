from .graph_service import GraphService


class DependencyManager:
    def __init__(self, repo_root: str, graph_path: str):
        self.gs = GraphService(repo_root, graph_path)

    def build(self):
        return self.gs.build_graph()

    def dependency_score(self, path: str) -> float:
        # simple metric: number of outgoing edges from file node
        rel = path
        node = f"file:{rel}"
        if node not in self.gs.graph:
            return 0.0
        return float(self.gs.graph.out_degree(node))

    def persist_graph(self):
        # GraphService already persists to gpickle when building
        return self.gs.build_graph()
