"""
Diagnostic script: Inspect FastAPI routes at runtime and compare with expectations
"""

import sys
sys.path.insert(0, '/d/projects/Next Projects/final project/final project/Wolv Coder')

try:
    from backend.app.main import app
    print("✓ FastAPI app imported successfully\n")
except Exception as e:
    print(f"✗ FAILED TO IMPORT APP: {e}\n")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Get all registered routes
print("=" * 80)
print("REGISTERED ROUTES (at runtime)")
print("=" * 80)

routes_found = []
for route in app.routes:
    route_dict = {
        "path": getattr(route, "path", "N/A"),
        "methods": getattr(route, "methods", set()),
        "name": getattr(route, "name", "N/A"),
    }
    routes_found.append(route_dict)
    if hasattr(route, "path"):
        methods_str = ", ".join(sorted(route.methods)) if route.methods else "N/A"
        print(f"{route.path:40s} | {methods_str:20s} | {route.name}")

print(f"\nTotal routes registered: {len(routes_found)}\n")

# Expected frontend routes
print("=" * 80)
print("EXPECTED FRONTEND ROUTES")
print("=" * 80)

expected_routes = [
    ("GET", "/health"),
    ("POST", "/workflow/state_run"),
    ("POST", "/workflow/stream_run"),
    ("GET", "/workflow/status"),
    ("POST", "/graph/build"),
    ("GET", "/search"),
    ("GET", "/projects/summary"),
    ("GET", "/repo/summaries"),
    ("GET", "/memory/summary"),
    ("GET", "/memory/query"),
    ("GET", "/observability/logs"),
    ("GET", "/observability/metrics"),
    ("GET", "/models"),
    ("POST", "/chat"),
    ("POST", "/chat/stream"),
    ("GET", "/workspaces"),
    ("POST", "/workspace/preview"),
    ("POST", "/workspace/validate"),
    ("POST", "/workspace/approve"),
    ("POST", "/workspace/apply"),
    ("POST", "/workspace/export"),
]

print("\n" + "=" * 80)
print("COMPARISON: Expected vs. Registered")
print("=" * 80)
print(f"{'Method':8s} | {'Endpoint':35s} | {'Registered':12s} | {'Status'}")
print("-" * 80)

registered_paths = {(m, r["path"]) for r in routes_found for m in (r["methods"] or ["*"])}

missing = []
for method, path in expected_routes:
    # Check if registered
    found = False
    for r in routes_found:
        if r["path"] == path and (method in r["methods"] or "*" in r["methods"]):
            found = True
            break
    
    status = "✓ YES" if found else "✗ MISSING"
    if not found:
        missing.append((method, path))
    
    print(f"{method:8s} | {path:35s} | {str(found):12s} | {status}")

print("\n" + "=" * 80)
if missing:
    print(f"MISSING: {len(missing)} routes not registered")
    for method, path in missing:
        print(f"  - {method} {path}")
else:
    print("✓ All expected routes registered!")

# Check for import/startup errors
print("\n" + "=" * 80)
print("DEPENDENCY CHECK")
print("=" * 80)

try:
    from backend.app.main import (
        sqlite_store, memory_manager, memory_v2, memory_service,
        agent_metrics, workspace_manager, exporter, version_manager,
        index_manager, symbol_indexer, dependency_manager, context_bundler,
        provider_router, observability, patch_ledger, workflow_locks
    )
    print("✓ All core dependencies imported successfully")
except Exception as e:
    print(f"✗ DEPENDENCY IMPORT ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
