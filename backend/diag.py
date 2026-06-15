"""
Diagnostic script: Inspect FastAPI routes at runtime and compare with expectations
"""

import sys
import os
os.chdir(r"D:\projects\Next Projects\final project\final project\Wolv Coder")
sys.path.insert(0, r"D:\projects\Next Projects\final project\final project\Wolv Coder")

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
expected_routes = [
    ("GET", "/health"),
    ("POST", "/workflow/state_run"),
    ("POST", "/workflow/stream_run"),
    ("GET", "/workflow/status"),
    ("POST", "/graph/build"),
    ("GET", "/search"),
]

print("=" * 80)
print("COMPARISON: Expected vs. Registered (Priority Routes)")
print("=" * 80)
print(f"{'Method':8s} | {'Endpoint':35s} | {'Registered':12s} | {'Status'}")
print("-" * 80)

missing = []
for method, path in expected_routes:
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
    print(f"MISSING: {len(missing)} priority routes NOT registered")
    for method, path in missing:
        print(f"  - {method} {path}")
else:
    print("✓ All priority routes registered!")
