import os
import heapq

files = []
for root, dirs, fns in os.walk("."):
    for fn in fns:
        try:
            p = os.path.join(root, fn)
            size = os.path.getsize(p)
            files.append((size, p))
        except Exception:
            pass
files = heapq.nlargest(50, files)
for s, p in files:
    print(f"{s / 1024 / 1024:.2f} MB\t{p}")
