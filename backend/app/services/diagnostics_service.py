import os
import time
from typing import Dict, Any

try:
    import psutil
except Exception:
    psutil = None


def system_diagnostics() -> Dict[str, Any]:
    info = {}
    info["time"] = time.time()
    # CPU
    try:
        if psutil:
            info["cpu_percent"] = psutil.cpu_percent(interval=0.1)
            info["cpu_count"] = psutil.cpu_count(logical=True)
            mem = psutil.virtual_memory()
            info["memory"] = {
                "total": mem.total,
                "available": mem.available,
                "percent": mem.percent,
            }
        else:
            info["cpu_count"] = os.cpu_count()
            info["cpu_percent"] = None
            info["memory"] = None
    except Exception as e:
        info["error"] = str(e)

    # Process
    try:
        pid = os.getpid()
        info["pid"] = pid
        if psutil:
            p = psutil.Process(pid)
            info["process"] = {"rss": p.memory_info().rss, "vms": p.memory_info().vms}
    except Exception as e:
        import logging

        logging.exception("Error while collecting process info")

    return info


def gpu_info() -> Dict[str, Any]:
    info = {"available": False, "gpus": []}
    try:
        # try GPUtil first
        try:
            import GPUtil

            gpus = GPUtil.getGPUs()
            for g in gpus:
                info["gpus"].append(
                    {
                        "id": g.id,
                        "name": g.name,
                        "memory_total": g.memoryTotal,
                        "memory_used": g.memoryUsed,
                        "load": g.load,
                    }
                )
            info["available"] = len(gpus) > 0
            return info
        except Exception:
            pass
        # fallback to nvidia-smi
        import subprocess

        r = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.used,utilization.gpu",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
        )
        if r.returncode == 0 and r.stdout:
            lines = [l.strip() for l in r.stdout.splitlines() if l.strip()]
            for i, line in enumerate(lines):
                parts = [p.strip() for p in line.split(",")]
                if len(parts) >= 4:
                    name, mem_total, mem_used, util = parts[:4]
                    info["gpus"].append(
                        {
                            "id": i,
                            "name": name,
                            "memory_total": int(float(mem_total)),
                            "memory_used": int(float(mem_used)),
                            "load": float(util),
                        }
                    )
            info["available"] = len(info["gpus"]) > 0
            return info
    except Exception as e:
        import logging

        logging.exception("Error while probing GPU info")
    return info


def repo_health(path: str) -> Dict[str, Any]:
    """Simple repository health heuristics and scores."""
    res = {"path": path, "ok": False}
    if not os.path.exists(path):
        res["error"] = "path not found"
        return res
    stats = {"files": 0, "py_files": 0, "js_files": 0, "tests": 0, "has_readme": False}
    func_count = 0
    class_count = 0
    for root, _dirs, files in os.walk(path):
        for fn in files:
            stats["files"] += 1
            if fn.lower().startswith("readme"):
                stats["has_readme"] = True
            if fn.endswith(".py"):
                stats["py_files"] += 1
                p = os.path.join(root, fn)
                try:
                    with open(p, "r", encoding="utf-8", errors="ignore") as f:
                        src = f.read()
                    from ..tools.ast_tools import extract_functions_and_classes

                    info = extract_functions_and_classes(src)
                    func_count += len(info.get("functions", []))
                    class_count += len(info.get("classes", []))
                except Exception:
                    pass
            if fn.endswith((".js", ".ts")):
                stats["js_files"] += 1
            if fn.startswith("test_") or fn.endswith("_test.py"):
                stats["tests"] += 1

    # basic scores
    avg_funcs = func_count / max(1, stats["py_files"])
    complexity_score = max(0, 100 - int(avg_funcs * 5))
    doc_score = 80 if stats["has_readme"] else 40
    test_score = min(100, stats["tests"] * 20)

    res.update(
        {
            "ok": True,
            "stats": stats,
            "functions": func_count,
            "classes": class_count,
            "scores": {
                "complexity": complexity_score,
                "documentation": doc_score,
                "tests": test_score,
                "overall": int(
                    (complexity_score * 0.5) + (doc_score * 0.3) + (test_score * 0.2)
                ),
            },
        }
    )
    return res
