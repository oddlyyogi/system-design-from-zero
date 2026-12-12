import os
import time

import psycopg

URL = os.environ["DATABASE_URL"]


def timed(label, fn, n=1000):
    start = time.perf_counter_ns()
    for _ in range(n):
        fn()
    per_call = (time.perf_counter_ns() - start) / n
    print(f"{label:<30}{per_call:>12,.0f} ns")


def lookup():
    return cache["abc"]


def query():
    return conn.execute("SELECT 1").fetchone()


def connect_and_query():
    with psycopg.connect(URL) as fresh:
        return fresh.execute("SELECT 1").fetchone()


cache = {"abc": "https://example.com"}
conn = psycopg.connect(URL)
timed("dictionary lookup in memory", lookup, n=1_000_000)
timed("query on an open connection", query)
timed("new connection, then query", connect_and_query, n=200)
