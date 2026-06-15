from fastapi.testclient import TestClient
import json
import os

from backend.app.main import app

ART = os.path.join("artifacts", "iteration-1")
os.makedirs(ART, exist_ok=True)

client = TestClient(app)

# health
try:
    h = client.get("/health")
    with open(os.path.join(ART, "health_client.json"), "w", encoding="utf-8") as f:
        json.dump(h.json(), f, indent=2)
    print("Wrote health_client.json")
except Exception as e:
    with open(os.path.join(ART, "health_client_error.txt"), "w", encoding="utf-8") as f:
        f.write(str(e))
    print("Health client failed")

# diagnostics unified
try:
    d = client.get("/diagnostics/unified")
    with open(os.path.join(ART, "diagnostics_unified_client.json"), "w", encoding="utf-8") as f:
        json.dump(d.json(), f, indent=2)
    print("Wrote diagnostics_unified_client.json")
except Exception as e:
    with open(os.path.join(ART, "diagnostics_client_error.txt"), "w", encoding="utf-8") as f:
        f.write(str(e))
    print("Diagnostics client failed")
