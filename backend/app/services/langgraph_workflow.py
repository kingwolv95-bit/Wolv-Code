from typing import Callable, Dict, Any, List


class Workflow:
    def __init__(self, name: str):
        self.name = name
        self.nodes: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}
        self.edges: Dict[str, List[str]] = {}

    def add_node(self, name: str, func: Callable[[Dict[str, Any]], Dict[str, Any]]):
        self.nodes[name] = func
        self.edges.setdefault(name, [])

    def add_edge(self, src: str, dst: str):
        self.edges.setdefault(src, []).append(dst)

    def run(self, input: Dict[str, Any]) -> Dict[str, Any]:
        state = {}
        # simple topological execution based on insertion order
        for name, fn in self.nodes.items():
            try:
                res = fn({**input, **state})
                state[name] = res
            except Exception as e:
                state[name] = {"error": str(e)}
        return state
