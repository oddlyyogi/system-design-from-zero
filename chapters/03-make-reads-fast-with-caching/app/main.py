import os
import time

import psycopg
import redis
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from codes import decode, encode

DB = os.environ["DATABASE_URL"]
cache = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
TTL = int(os.environ.get("CACHE_TTL", "300"))
DB_DELAY = float(os.environ.get("DB_DELAY", "0"))
app = FastAPI()


class NewLink(BaseModel):
    url: str


@app.post("/links", status_code=201)
def shorten(link: NewLink):
    with psycopg.connect(DB) as conn:
        row = conn.execute(
            "INSERT INTO links (url) VALUES (%s) RETURNING id", (link.url,)
        ).fetchone()
    return {"code": encode(row[0])}


def load_url(code):
    cache.incr("stats:db_reads")
    time.sleep(DB_DELAY)  # pretend the database is busy
    with psycopg.connect(DB) as conn:
        row = conn.execute(
            "SELECT url FROM links WHERE id = %s", (decode(code),)
        ).fetchone()
    return row[0] if row else None


def cached_url(code):
    key = f"link:{code}"
    while True:
        url = cache.get(key)
        if url is not None:
            return url
        if cache.set(f"lock:{code}", "1", nx=True, ex=5):
            break
        time.sleep(0.01)
    url = load_url(code)
    if url is not None:
        cache.set(key, url, ex=TTL)
    cache.delete(f"lock:{code}")
    return url


@app.get("/admin/stats")
def stats():
    info = cache.info("stats")
    hits, misses = info["keyspace_hits"], info["keyspace_misses"]
    return {
        "hits": hits,
        "misses": misses,
        "hit_ratio": round(hits / max(hits + misses, 1), 3),
        "db_reads": int(cache.get("stats:db_reads") or 0),
        "evicted_keys": info["evicted_keys"],
    }


@app.delete("/links/{code}", status_code=204)
def remove(code: str):
    with psycopg.connect(DB) as conn:
        conn.execute("DELETE FROM links WHERE id = %s", (decode(code),))
    cache.delete(f"link:{code}")


@app.get("/{code}")
def follow(code: str):
    url = cached_url(code)
    if url is None:
        raise HTTPException(status_code=404)
    headers = {"Cache-Control": "public, s-maxage=10"}
    return RedirectResponse(url, status_code=302, headers=headers)
