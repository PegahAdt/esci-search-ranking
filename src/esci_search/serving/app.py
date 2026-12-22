"""HTTP API: /search, /healthz, /metrics.

Environment: ESCI_ARTIFACT (directory), ESCI_SYSTEM and ESCI_THREADS (optional overrides),
ESCI_RATE_PER_MINUTE (per client address, 0 turns it off), ESCI_MAX_CONCURRENT.
"""

import os
import threading
import time
from collections import OrderedDict
from contextlib import asynccontextmanager
from pathlib import Path

import numpy as np
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

from ..engine import Engine

MAX_QUERY_CHARS = 200
BUCKETS = (1, 2, 5, 10, 20, 35, 50, 75, 100, 150, 200, 300, 400, 500, 750, 1000, 2000, 5000)
STAGE_MS = Histogram(
    "search_stage_ms", "Time per stage in milliseconds", ["stage"], buckets=BUCKETS
)
SEARCHES = Counter("search_requests_total", "Searches answered", ["reranked"])
REFUSED = Counter("search_refused_total", "Requests refused", ["reason"])
ACTIVE = Gauge("search_active", "Searches running now")


class RateLimiter:
    """Token bucket per client address, in memory. Old clients are forgotten."""

    def __init__(self, per_minute: int, clients: int = 10_000) -> None:
        self.per_minute, self.clients = per_minute, clients
        self.buckets: OrderedDict[str, tuple[float, float]] = OrderedDict()
        self.lock = threading.Lock()

    def allow(self, client: str, now: float) -> bool:
        if self.per_minute <= 0:
            return True
        with self.lock:
            tokens, last = self.buckets.pop(client, (float(self.per_minute), now))
            tokens = min(self.per_minute, tokens + (now - last) * self.per_minute / 60)
            allowed = tokens >= 1
            self.buckets[client] = (tokens - 1 if allowed else tokens, now)
            if len(self.buckets) > self.clients:
                self.buckets.popitem(last=False)
            return allowed


class Titles:
    def __init__(self, path: Path) -> None:
        self.data = np.load(path / "titles.npy")
        self.offsets = np.load(path / "title_offsets.npy")

    def __getitem__(self, row: int) -> str:
        return bytes(self.data[self.offsets[row] : self.offsets[row + 1]]).decode()


@asynccontextmanager
async def lifespan(app: FastAPI):
    path = Path(os.environ["ESCI_ARTIFACT"])
    overrides: dict[str, str | int] = {}
    if os.environ.get("ESCI_THREADS"):
        overrides["threads"] = int(os.environ["ESCI_THREADS"])
    if os.environ.get("ESCI_SYSTEM"):
        overrides["system"] = os.environ["ESCI_SYSTEM"]
    app.state.engine = Engine(path, **overrides)
    app.state.titles = Titles(path)
    app.state.limiter = RateLimiter(int(os.environ.get("ESCI_RATE_PER_MINUTE", "60")))
    # Above this many waiting requests a quick 503 is kinder than a long queue.
    app.state.slots = threading.BoundedSemaphore(int(os.environ.get("ESCI_MAX_CONCURRENT", "32")))
    app.state.engine.search("warm up query")
    yield


app = FastAPI(title="ESCI product search", lifespan=lifespan)


@app.get("/healthz")
def healthz(request: Request) -> dict:
    engine = request.app.state.engine
    return {"status": "ok", "system": engine.config.system, "products": len(engine.ids)}


@app.get("/metrics")
def metrics() -> PlainTextResponse:
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/search")
def search(
    request: Request,
    q: str = Query(min_length=1, max_length=MAX_QUERY_CHARS),
    k: int = Query(10, ge=1, le=50),
) -> dict:
    state = request.app.state
    client = request.client.host if request.client else "unknown"
    if not state.limiter.allow(client, time.monotonic()):
        REFUSED.labels("rate").inc()
        raise HTTPException(429, "too many requests")
    query = " ".join(q.split())
    if not query:
        raise HTTPException(422, "empty query")
    if not state.slots.acquire(blocking=False):
        REFUSED.labels("busy").inc()
        raise HTTPException(503, "busy, try again")
    try:
        with ACTIVE.track_inprogress():
            result = state.engine.search(query)
    finally:
        state.slots.release()
    for stage, ms in result.timings_ms.items():
        STAGE_MS.labels(stage).observe(ms)
    SEARCHES.labels(str(result.reranked).lower()).inc()
    return {
        "query": query,
        "system": state.engine.config.system,
        "reranked": result.reranked,
        "gate_probability": result.gate_probability,
        "results": [
            {
                "rank": i + 1,
                "product_id": state.engine.ids[row].decode(),
                "title": state.titles[row],
                "score": round(float(score), 6),
            }
            for i, (row, score) in enumerate(zip(result.rows[:k], result.scores[:k], strict=True))
        ],
        "timings_ms": {name: round(ms, 3) for name, ms in result.timings_ms.items()},
    }
