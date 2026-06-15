import ast
import subprocess
import os
from typing import Dict, Any


def validate_python_file(path: str) -> Dict[str, Any]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            src = f.read()
        ast.parse(src)
        return {"path": path, "syntax": "ok"}
    except Exception as e:
        return {"path": path, "syntax": "error", "error": str(e)}


def npm_build_check(path: str) -> Dict[str, Any]:
    # run npm run build if package.json exists
    pkg = os.path.join(path, "package.json")
    if not os.path.exists(pkg):
        return {"path": path, "npm_build": "skipped", "reason": "no package.json"}
    try:
        # run in the directory
        p = subprocess.run(
            ["npm", "run", "build"],
            cwd=path,
            capture_output=True,
            text=True,
            timeout=120,
        )
        ok = p.returncode == 0
        return {
            "path": path,
            "npm_build": "ok" if ok else "failed",
            "stdout": p.stdout,
            "stderr": p.stderr,
        }
    except Exception as e:
        return {"path": path, "npm_build": "error", "error": str(e)}


def run_flake8(path: str) -> Dict[str, Any]:
    # run flake8 across the provided path
    try:
        p = subprocess.run(
            ["flake8", "--format=json", path],
            capture_output=True,
            text=True,
            timeout=60,
        )
        out = p.stdout.strip()
        if not out:
            return {"path": path, "flake8": "ok", "errors": []}
        try:
            import json

            parsed = json.loads(out)
            return {"path": path, "flake8": "issues", "errors": parsed}
        except Exception:
            return {"path": path, "flake8": "issues", "raw": out}
    except FileNotFoundError:
        return {"path": path, "flake8": "not_installed"}
    except Exception as e:
        return {"path": path, "flake8": "error", "error": str(e)}
