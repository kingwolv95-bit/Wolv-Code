import os
import shutil
import json
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
DATA_DIR = BACKEND / "data"
SAMPLE = BACKEND / "sample_project"
ART = ROOT / "artifacts" / "iteration-1"
ART.mkdir(parents=True, exist_ok=True)

# create a sample project with multiple files
if SAMPLE.exists():
    shutil.rmtree(SAMPLE)
SAMPLE.mkdir(parents=True)

# write files
(SAMPLE / "README.md").write_text("# Sample Project\n\nThis is a generated sample project.\n")
(SAMPLE / "requirements.txt").write_text("")

app_py = '''"""Sample app module"""

def greet(name: str) -> str:
    """Return greeting for name."""
    return f"Hello, {name}!"


class Greeter:
    """Simple greeter class"""
    def __init__(self, prefix: str = "Hello"):
        self.prefix = prefix

    def greet(self, name: str):
        """Greet by name."""
        return f"{self.prefix}, {name}"
'''

(SAMPLE / "app.py").write_text(app_py)

# add a small test
tests_dir = SAMPLE / "tests"
tests_dir.mkdir()
(tests_dir / "test_app.py").write_text('''from app import greet\n\n\ndef test_greet():\n    assert greet('world') == 'Hello, world!'\n''')

# Now import the WorkspaceManager and create a workspace under backend/data
import sys
sys.path.insert(0, str(BACKEND))
from app.services.workspace_manager import WorkspaceManager

wm = WorkspaceManager(str(DATA_DIR))
meta = wm.create_workspace(str(SAMPLE))
print("workspace_meta:", json.dumps(meta, indent=2))

ws_path = meta.get("workspace_path")
# inspect generated workspace files
report = {"workspace": meta, "files": []}
for root, _dirs, fns in os.walk(ws_path):
    for fn in fns:
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, ws_path)
        item = {"path": rel, "size": os.path.getsize(p)}
        if fn.endswith('.py'):
            try:
                src = open(p, 'r', encoding='utf-8').read()
                tree = ast.parse(src)
                funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
                classes = [n for n in tree.body if isinstance(n, ast.ClassDef)]
                func_info = []
                for f in funcs:
                    doc = ast.get_docstring(f)
                    func_info.append({"name": f.name, "has_doc": bool(doc)})
                class_info = []
                for c in classes:
                    methods = [m for m in c.body if isinstance(m, ast.FunctionDef)]
                    class_info.append({"name": c.name, "methods": [m.name for m in methods]})
                item['python'] = {"functions": func_info, "classes": class_info}
            except Exception as e:
                item['python_error'] = str(e)
        report['files'].append(item)

with open(ART / 'generated_project_report.json', 'w', encoding='utf-8') as f:
    json.dump(report, f, indent=2)

print('Wrote report:', ART / 'generated_project_report.json')
