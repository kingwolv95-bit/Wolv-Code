import requests
import json
import time

BASE_URL = "http://localhost:8000"

# Test configuration: (method, path, payload, description)
tests = [
    ("GET", "/health", None, "Health check"),
    ("GET", "/projects/summary", None, "Get projects summary"),
    ("GET", "/repo/summaries", None, "Get repository summaries"),
    ("GET", "/search?q=test", None, "Search functionality"),
    ("GET", "/memory/summary", None, "Memory summary"),
    ("GET", "/memory/query?kind=project", None, "Memory query"),
    ("GET", "/observability/logs?limit=10", None, "Observability logs"),
    ("GET", "/observability/metrics?limit=100", None, "Observability metrics"),
    ("GET", "/models", None, "List available models"),
    ("POST", "/workflow/state_run", {"task": {"type": "analyze", "path": "."}}, "Workflow state run"),
    ("POST", "/workflow/stream_run", {"task": {"type": "analyze", "path": "."}}, "Workflow stream run (SSE)"),
    ("GET", "/workflow/status?run_id=test-run-123", None, "Get workflow status"),
    ("POST", "/graph/build", {"path": "."}, "Build dependency graph"),
    ("GET", "/workspaces", None, "List workspaces"),
    ("POST", "/workspace/preview", {"workspace_id": "test-ws"}, "Workspace preview"),
    ("POST", "/workspace/validate", {"workspace_id": "test-ws", "diffs": []}, "Workspace validate"),
    ("POST", "/workspace/approve", {"workspace_id": "test-ws"}, "Workspace approve"),
    ("POST", "/workspace/apply", {"workspace_id": "test-ws"}, "Workspace apply"),
    ("POST", "/workspace/export", {"workspace_id": "test-ws"}, "Workspace export"),
    ("POST", "/chat", {"messages": [{"role": "user", "content": "test"}]}, "Chat endpoint"),
    ("POST", "/chat/stream", {"messages": [{"role": "user", "content": "test"}]}, "Chat stream (SSE)"),
    ("GET", "/ollama/status", None, "Ollama provider status"),
    ("POST", "/memory/add", {"kind": "project", "data": {"name": "test"}}, "Memory add"),
]

results = []

print("\nTesting Backend Endpoints...")
print("=" * 80)

for method, path, payload, desc in tests:
    url = f"{BASE_URL}{path}"
    
    try:
        start = time.time()
        if method == "GET":
            r = requests.get(url, timeout=3)
        else:
            r = requests.post(url, json=payload, timeout=3)
        duration = time.time() - start
        
        # Get response body (truncate if large)
        try:
            body = r.json()
            body_str = json.dumps(body)[:200]
        except:
            body_str = r.text[:200]
        
        works = "YES" if r.status_code < 400 else "NO"
        status = r.status_code
        
        print(f"{works:3s} | {method:6s} {path:40s} | {status} | {duration:.2f}s")
        
        results.append({
            "endpoint": path,
            "method": method,
            "description": desc,
            "status_code": status,
            "works": works,
            "duration": round(duration, 2),
            "response_sample": body_str
        })
        
    except requests.exceptions.Timeout:
        print(f"NO  | {method:6s} {path:40s} | TIMEOUT")
        results.append({
            "endpoint": path,
            "method": method,
            "description": desc,
            "status_code": "TIMEOUT",
            "works": "NO",
            "duration": 3.0,
            "response_sample": "Connection timeout"
        })
    except Exception as e:
        print(f"NO  | {method:6s} {path:40s} | ERROR: {str(e)[:30]}")
        results.append({
            "endpoint": path,
            "method": method,
            "description": desc,
            "status_code": "ERROR",
            "works": "NO",
            "duration": 0,
            "response_sample": str(e)[:100]
        })

print("=" * 80)

# Write results to JSON for parsing
with open("backend_test_results.json", "w") as f:
    json.dump(results, f, indent=2)

# Summary
working = [r for r in results if r["works"] == "YES"]
print(f"\nSummary: {len(working)}/{len(results)} endpoints working")
print(f"Saved detailed results to backend_test_results.json")
