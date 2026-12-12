import os
import sys
import time

import psycopg

DB = os.environ["DATABASE_URL"]


def write(count):
    with psycopg.connect(DB, autocommit=True) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS ledger (id bigint PRIMARY KEY)"
        )
        start = conn.execute(
            "SELECT coalesce(max(id), 0) FROM ledger"
        ).fetchone()[0]
        began = time.perf_counter()
        for i in range(start + 1, start + count + 1):
            conn.execute("INSERT INTO ledger (id) VALUES (%s)", (i,))
        seconds = time.perf_counter() - began
    print(f"acknowledged writes {start + 1}..{start + count}")
    print(f"{seconds * 1000 / count:.2f} ms per write")


write(int(sys.argv[1]))
