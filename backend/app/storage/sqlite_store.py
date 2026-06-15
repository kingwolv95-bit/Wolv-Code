import sqlite3
import threading
import os
from typing import Optional

try:
    import sqlite3  # type: ignore

    _HAS_SQLITE = True
except Exception:
    sqlite3 = None
    _HAS_SQLITE = False


if _HAS_SQLITE:

    class SQLiteStore:
        def __init__(self, path: str):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            # set a generous timeout and allow cross-thread use
            self.conn = sqlite3.connect(path, timeout=30.0, check_same_thread=False)
            try:
                # reduce contention by enabling WAL and setting busy timeout
                self.conn.execute("PRAGMA journal_mode=WAL")
                self.conn.execute("PRAGMA busy_timeout=30000")
            except Exception:
                pass
            self._lock = threading.Lock()
            self._init()

        def _init(self):
            import time as _time

            retries = 10
            delay = 0.01
            for i in range(retries):
                try:
                    with self._lock:
                        c = self.conn.cursor()
                        c.execute(
                            """CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, value TEXT)"""
                        )
                        c.execute(
                            """CREATE TABLE IF NOT EXISTS snapshots (id TEXT PRIMARY KEY, meta TEXT)"""
                        )
                        c.execute(
                            """CREATE TABLE IF NOT EXISTS logs (id TEXT PRIMARY KEY, ts REAL, level TEXT, payload TEXT)"""
                        )
                        self.conn.commit()
                    return
                except sqlite3.OperationalError as e:
                    if "locked" in str(e).lower() and i < retries - 1:
                        _time.sleep(delay)
                        delay *= 2
                        continue
                    raise

        def set(self, key: str, value: str):
            import time as _time

            retries = 5
            for i in range(retries):
                try:
                    with self._lock:
                        c = self.conn.cursor()
                        c.execute(
                            "REPLACE INTO cache (key, value) VALUES (?,?)", (key, value)
                        )
                        self.conn.commit()
                    return
                except sqlite3.OperationalError as e:
                    if "locked" in str(e).lower() and i < retries - 1:
                        _time.sleep(0.05)
                        continue
                    raise

        def get(self, key: str) -> Optional[str]:
            import time as _time

            retries = 5
            delay = 0.02
            for i in range(retries):
                try:
                    with self._lock:
                        c = self.conn.cursor()
                        c.execute("SELECT value FROM cache WHERE key=?", (key,))
                        r = c.fetchone()
                    return r[0] if r else None
                except sqlite3.OperationalError as e:
                    if "locked" in str(e).lower() and i < retries - 1:
                        _time.sleep(delay)
                        delay *= 2
                        continue
                    raise

        def list_keys(self, prefix: Optional[str] = None):
            import time as _time

            retries = 5
            delay = 0.02
            for i in range(retries):
                try:
                    with self._lock:
                        c = self.conn.cursor()
                        if prefix:
                            like = prefix + "%"
                            c.execute("SELECT key FROM cache WHERE key LIKE ?", (like,))
                        else:
                            c.execute("SELECT key FROM cache")
                        rows = c.fetchall()
                    return [r[0] for r in rows]
                except sqlite3.OperationalError as e:
                    if "locked" in str(e).lower() and i < retries - 1:
                        _time.sleep(delay)
                        delay *= 2
                        continue
                    raise

        def add_log(self, id: str, ts: float, level: str, payload: str):
            import time as _time

            retries = 5
            for i in range(retries):
                try:
                    with self._lock:
                        c = self.conn.cursor()
                        c.execute(
                            "REPLACE INTO logs (id, ts, level, payload) VALUES (?,?,?,?)",
                            (id, ts, level, payload),
                        )
                        self.conn.commit()
                    return
                except sqlite3.OperationalError as e:
                    if "locked" in str(e).lower() and i < retries - 1:
                        _time.sleep(0.05)
                        continue
                    raise

        def list_logs(self, limit: int = 100):
            import time as _time

            retries = 5
            delay = 0.02
            for i in range(retries):
                try:
                    with self._lock:
                        c = self.conn.cursor()
                        c.execute(
                            "SELECT id, ts, level, payload FROM logs ORDER BY ts DESC LIMIT ?",
                            (limit,),
                        )
                        rows = c.fetchall()
                    return rows
                except sqlite3.OperationalError as e:
                    if "locked" in str(e).lower() and i < retries - 1:
                        _time.sleep(delay)
                        delay *= 2
                        continue
                    raise
else:
    # Fallback in-memory store when sqlite3 is unavailable or import fails
    class SQLiteStore:
        def __init__(self, path: str = None):
            self._d = {}
            self._logs = []

        def set(self, key: str, value: str):
            self._d[key] = value

        def get(self, key: str):
            return self._d.get(key)

        def list_keys(self, prefix: Optional[str] = None):
            if prefix:
                return [k for k in self._d.keys() if k.startswith(prefix)]
            return list(self._d.keys())

        def add_log(self, id: str, ts: float, level: str, payload: str):
            self._logs.append((id, ts, level, payload))

        def list_logs(self, limit: int = 100):
            return list(reversed(self._logs))[:limit]
