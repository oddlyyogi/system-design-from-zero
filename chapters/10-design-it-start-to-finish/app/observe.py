import json
import logging
import time
import uuid

from fastapi import Request
from prometheus_client import Counter, Histogram

REDIRECTS = Counter("shorty_redirects_total", "Redirects", ["status"])
REDIRECT_SECONDS = Histogram(
    "shorty_redirect_seconds",
    "Time to answer a redirect",
    buckets=[0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1],
)


class JsonFormatter(logging.Formatter):
    def format(self, record):
        line = {"time": self.formatTime(record), "level": record.levelname}
        line["msg"] = record.getMessage()
        line.update(getattr(record, "fields", {}))
        return json.dumps(line)


def make_logger():
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    log = logging.getLogger("shorty")
    log.addHandler(handler)
    log.setLevel(logging.INFO)
    return log


log = make_logger()


async def observe(request: Request, call_next):
    request_id = request.headers.get("x-request-id") or uuid.uuid4().hex
    start = time.perf_counter()
    response = await call_next(request)
    seconds = time.perf_counter() - start
    route = getattr(request.scope.get("route"), "path", "")
    if route == "/{code}":
        REDIRECTS.labels(str(response.status_code)).inc()
        REDIRECT_SECONDS.observe(seconds)
    response.headers["x-request-id"] = request_id
    fields = {
        "request_id": request_id,
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "ms": round(seconds * 1000, 2),
    }
    log.info("request", extra={"fields": fields})
    return response
