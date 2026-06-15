import os


def get_size(path):
    total = 0
    for root, dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except Exception:
                pass
    return total


if __name__ == "__main__":
    p = "data"
    if not os.path.exists(p):
        print("no data dir")
    else:
        total = get_size(p)
        print(f"data size MB: {total / 1024 / 1024:.2f}")
        # list top-level subdirs by size
        subs = []
        for name in os.listdir(p):
            sp = os.path.join(p, name)
            if os.path.isdir(sp):
                subs.append((get_size(sp), name))
        subs.sort(reverse=True)
        for s, n in subs[:20]:
            print(f"{n}: {s / 1024 / 1024:.2f} MB")
