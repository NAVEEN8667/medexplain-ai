"""
In-memory per-IP rate limiter for FastAPI routes.
Configurable via the RATE_LIMIT_PER_MINUTE environment variable.
"""

import os
import time
from collections import defaultdict
from fastapi import Request, HTTPException


class InMemoryRateLimiter:
    """
    Sliding-window in-memory rate limiter grouped by client IP address.
    """

    def __init__(self, requests_per_minute: int | None = None):
        self.rpm = (
            requests_per_minute
            if requests_per_minute is not None
            else int(os.getenv("RATE_LIMIT_PER_MINUTE", "10"))
        )
        self.window_seconds = 60.0
        self._requests: dict[str, list[float]] = defaultdict(list)

    def check(self, request: Request) -> None:
        """
        Check if the requesting client has exceeded the rate limit.
        Raises HTTPException(429) if exceeded.
        """
        # If rate limit is 0 or negative, disable rate limiting
        if self.rpm <= 0:
            return

        client_ip = "unknown"
        if request.client and request.client.host:
            client_ip = request.client.host

        now = time.time()
        cutoff = now - self.window_seconds

        # Clean expired timestamps
        self._requests[client_ip] = [
            t for t in self._requests[client_ip] if t > cutoff
        ]

        if len(self._requests[client_ip]) >= self.rpm:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded: maximum {self.rpm} requests per minute.",
            )

        self._requests[client_ip].append(now)


# Default global instance
limiter = InMemoryRateLimiter()
