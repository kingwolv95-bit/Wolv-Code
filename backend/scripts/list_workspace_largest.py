import os
import heapq

base = "data/workspaces"
if not os.path.exists(base):
    print("no workspaces dir")
    exit(0)
files = []
for root, dirs, fns in os.walk(base):
    for fn in fns:
        try:
            p = os.path.join(root, fn)
            size = os.path.getsize(p)
            files.append((size, p))
        except Exception:
            pass
files = heapq.nlargest(100, files)
print("Top files:")
for s, p in files[:30]:
    print(f"{s / 1024 / 1024:.2f} MB\t{p}")

# top-level workspace dirs by size
from collections import defaultdict

dirsizes = defaultdict(int)
for root, dirs, fns in os.walk(base):
    for fn in fns:
        try:
            p = os.path.join(root, fn)
            dirsizes[root] += os.path.getsize(p)
        except Exception:
            pass
# aggregate to immediate child of base
agg = defaultdict(int)
for path, size in dirsizes.items():
    rel = os.path.relpath(path, base)
    top = rel.split(os.sep)[0]
    agg[top] += size
print("\nTop workspace dirs:")
for k, v in sorted(agg.items(), key=lambda x: x[1], reverse=True)[:20]:
    print(f"{k}: {v / 1024 / 1024:.2f} MB")
