#!/usr/bin/env python3
"""Simple scorer for iteration artifacts.
Writes artifacts/iteration-1/scores.csv based on health.json presence.
"""
import json
import os
import csv

ART_DIR = os.path.join("artifacts", "iteration-1")
os.makedirs(ART_DIR, exist_ok=True)

health_path = os.path.join(ART_DIR, "health.json")
score_rows = []
if os.path.exists(health_path):
    try:
        h = json.load(open(health_path, "r", encoding="utf-8"))
        score = 100 if h.get("ok") else 0
    except Exception:
        score = 0
else:
    score = 0

score_rows.append(("health", score))

out_csv = os.path.join(ART_DIR, "scores.csv")
with open(out_csv, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["service", "score"]) 
    for r in score_rows:
        w.writerow(r)

print(f"Wrote {out_csv}")
