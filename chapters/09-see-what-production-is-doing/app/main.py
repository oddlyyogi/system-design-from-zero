import os
import random
import time
import uuid
from datetime import datetime, timezone

import httpx
import redis
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse, Response
from opentelemetry import trace
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from psycopg_pool import ConnectionPool
from pydantic import BaseModel

import tracing
from breaker import Breaker, BreakerOpen
from codes import decode, random_code
from events import Publisher
from observe import observe
from retry import retry
from ring import Ring

read_pool = ConnectionPool(os.environ["READ_URL"], max_size=10, open=True)
SHARD_URL = "postgresql://postgres:shorty@{}/postgres"
SHARDS = ["shard0", "shard1", "shard2"]
shards = {
    name: ConnectionPool(SHARD_URL.format(name), max_size=5, open=True)
    for name in SHARDS
}
ring = Ring(SHARDS)
events = Publisher(os.environ["RABBIT_URL"])
SCANNER_URL = os.environ["SCANNER_URL"]
scanner = httpx.Client(timeout=1.0)
breaker = Breaker(max_failures=5, reset_after=10)
cache = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
TTL = int(os.environ.get("CACHE_TTL", "300"))
DB_DELAY = float(os.environ.get("DB_DELAY", "0"))
ERROR_RATE = float(os.environ.get("ERROR_RATE", "0"))
tracer = trace.get_tracer("shorty")
app = FastAPI()
app.middleware("http")(observe)
if os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT"):
    tracing.setup(app)


class NewLink(BaseModel):
    url: str


def shard_for(code):
    return shards[ring.node_for(code)]


def insert_link(url):
    while True:
        code = random_code()
        with shard_for(code).connection() as conn:
            row = conn.execute(
                """INSERT INTO links (code, url) VALUES (%s, %s)
                   ON CONFLICT (code) DO NOTHING RETURNING code""",
                (code, url),
            ).fetchone()
        if row is not None:
            return code


def scan(url):
    response = scanner.post(SCANNER_URL, json={"url": url})
    response.raise_for_status()
    return response.json()["safe"]


def is_safe(url):
    return breaker.call(
        lambda: retry(lambda: scan(url), errors=(httpx.HTTPError,))
    )


@app.post("/links", status_code=201)
def shorten(link: NewLink):
    try:
        safe = is_safe(link.url)
    except (httpx.HTTPError, BreakerOpen):
        raise HTTPException(status_code=503, detail="scanner unavailable")
    if not safe:
        raise HTTPException(status_code=400, detail="unsafe link")
    code = insert_link(link.url)
    cache.set(f"link:{code}", link.url, ex=TTL)  # read-your-writes
    return {"code": code}


def load_url(code):
    cache.incr("stats:db_reads")
    time.sleep(DB_DELAY)  # pretend the database is busy
    with tracer.start_as_current_span("shard query"):
        with shard_for(code).connection() as conn:
            row = conn.execute(
                "SELECT url FROM links WHERE code = %s", (code,)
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


@tracer.start_as_current_span("publish click")
def record_click(code):
    events.publish({
        "event_id": str(uuid.uuid4()),
        "link_id": decode(code),
        "clicked_at": datetime.now(timezone.utc).isoformat(),
    })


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
        "breaker": breaker.state,
    }


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/links/{code}/stats")
def link_stats(code: str):
    with read_pool.connection() as conn:
        rows = conn.execute(
            """SELECT date_trunc('day', clicked_at)::date, count(*)
               FROM clicks
               WHERE link_id = %s AND clicked_at > now() - interval '7 days'
               GROUP BY 1 ORDER BY 1""",
            (decode(code),),
        ).fetchall()
    days = [{"day": day, "clicks": n} for day, n in rows]
    return {"code": code, "days": days}


@app.delete("/links/{code}", status_code=204)
def remove(code: str):
    with shard_for(code).connection() as conn:
        conn.execute("DELETE FROM links WHERE code = %s", (code,))
    cache.delete(f"link:{code}")


@app.get("/{code}")
def follow(code: str):
    if random.random() < ERROR_RATE:
        raise HTTPException(status_code=500, detail="injected error")
    url = cached_url(code)
    if url is None:
        raise HTTPException(status_code=404)
    record_click(code)
    headers = {"Cache-Control": "public, s-maxage=10"}
    return RedirectResponse(url, status_code=302, headers=headers)
