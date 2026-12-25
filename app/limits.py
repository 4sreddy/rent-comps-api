import time
from threading import Lock
from typing import Annotated

from fastapi import Depends, HTTPException, Request, Response

from app.auth import require_api_key
from app.models import ApiKey

REQUESTS_PER_MINUTE = 60
CACHE_SECONDS = 3600


class RateLimiter:
    def __init__(self, limit, seconds=60):
        self.limit = limit
        self.seconds = seconds
        self.windows = {}
        self.lock = Lock()

    def hit(self, client_id):
        """Count one request. Return (requests left, seconds until reset)."""
        now = time.monotonic()
        with self.lock:
            started, count = self.windows.get(client_id, (now, 0))
            if now - started >= self.seconds:
                started, count = now, 0
            count += 1
            self.windows[client_id] = (started, count)

        reset = int(self.seconds - (now - started)) + 1
        return self.limit - count, reset


limiter = RateLimiter(REQUESTS_PER_MINUTE)


def check_rate_limit(
    request: Request,
    response: Response,
    api_key: Annotated[ApiKey, Depends(require_api_key)],
):
    request.state.client_name = api_key.name

    remaining, reset = limiter.hit(api_key.id)
    if remaining < 0:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit reached. Try again in {reset} seconds.",
            headers={"Retry-After": str(reset)},
        )

    response.headers["X-RateLimit-Limit"] = str(limiter.limit)
    response.headers["X-RateLimit-Remaining"] = str(remaining)


def add_cache_header(response: Response):
    response.headers["Cache-Control"] = f"private, max-age={CACHE_SECONDS}"