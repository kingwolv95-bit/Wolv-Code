import ast
from typing import List, Tuple


def chunk_python_source(path: str, src: str) -> List[Tuple[str, str]]:
    """Return list of (key, text) chunks for a python source file.

    Keys are of the form `path::function:name` or `path::class:name` or `path::module`.
    """
    chunks = []
    try:
        tree = ast.parse(src)
    except Exception:
        return [(path, src)]

    # module-level chunk
    chunks.append((f"{path}::module", src))

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            try:
                start = node.lineno - 1
                end = node.end_lineno
                lines = src.splitlines()
                snippet = "\n".join(lines[start:end])
                chunks.append((f"{path}::function:{node.name}", snippet))
            except Exception:
                continue
        if isinstance(node, ast.ClassDef):
            try:
                start = node.lineno - 1
                end = node.end_lineno
                lines = src.splitlines()
                snippet = "\n".join(lines[start:end])
                chunks.append((f"{path}::class:{node.name}", snippet))
            except Exception:
                continue

    return chunks


def extract_functions_and_classes(src: str) -> dict:
    """Return a dict with lists of function and class names and basic metadata."""
    funcs = []
    classes = []
    try:
        tree = ast.parse(src)
    except Exception:
        return {"functions": [], "classes": []}

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            funcs.append({"name": node.name, "lineno": getattr(node, "lineno", None)})
        if isinstance(node, ast.ClassDef):
            classes.append({"name": node.name, "lineno": getattr(node, "lineno", None)})

    return {"functions": funcs, "classes": classes}


from typing import List, Dict, Any


def parse_python_source(source: str) -> ast.AST:
    return ast.parse(source)


def extract_functions_and_classes(source: str) -> Dict[str, Any]:
    tree = parse_python_source(source)
    funcs = []
    classes = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            funcs.append({"name": node.name, "lineno": node.lineno})
        if isinstance(node, ast.ClassDef):
            classes.append({"name": node.name, "lineno": node.lineno})
    return {"functions": funcs, "classes": classes}
