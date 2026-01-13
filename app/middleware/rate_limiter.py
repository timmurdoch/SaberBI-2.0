"""
Rate limiting middleware using Redis for distributed rate limiting.
"""
import time
import redis
from typing import Optional, Tuple
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from fastapi import status
from config.settings import settings
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    """Redis-backed rate limiter using sliding window algorithm."""

    def __init__(self, redis_url: str):
        """Initialize Redis connection."""
        try:
            self.redis_client = redis.from_url(redis_url, decode_responses=True)
            self.redis_client.ping()
            logger.info("Redis connection established for rate limiting")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self.redis_client = None

    def is_rate_limited(
        self,
        key: str,
        max_requests: int,
        window_seconds: int
    ) -> Tuple[bool, dict]:
        """
        Check if rate limit is exceeded using sliding window.

        Args:
            key: Unique identifier (e.g., IP address or user ID)
            max_requests: Maximum requests allowed in window
            window_seconds: Time window in seconds

        Returns:
            (is_limited, rate_limit_info) tuple
        """
        if self.redis_client is None:
            # If Redis is unavailable, allow the request (fail open)
            logger.warning("Redis unavailable, rate limiting disabled")
            return False, {}

        try:
            current_time = time.time()
            window_start = current_time - window_seconds

            # Remove old entries outside the window
            self.redis_client.zremrangebyscore(key, 0, window_start)

            # Count requests in current window
            current_count = self.redis_client.zcard(key)

            # Calculate rate limit headers
            rate_limit_info = {
                "limit": max_requests,
                "remaining": max(0, max_requests - current_count),
                "reset": int(current_time + window_seconds)
            }

            if current_count >= max_requests:
                # Rate limit exceeded
                return True, rate_limit_info

            # Add current request to window
            self.redis_client.zadd(key, {str(current_time): current_time})

            # Set expiry on key (cleanup)
            self.redis_client.expire(key, window_seconds)

            return False, rate_limit_info

        except Exception as e:
            logger.error(f"Rate limiter error: {e}")
            # Fail open - allow request if Redis fails
            return False, {}


# Global rate limiter instance
rate_limiter = RateLimiter(settings.REDIS_URL)


# Endpoint-specific rate limits (requests per minute)
ENDPOINT_LIMITS = {
    "/auth/login": (5, 900),  # 5 requests per 15 minutes
    "/auth/password-reset": (3, 3600),  # 3 requests per hour
    "/facilities/upload-csv": (10, 3600),  # 10 uploads per hour
    "/data/upload-dataset/": (10, 3600),  # 10 uploads per hour
    "/data/query/": (60, 60),  # 60 queries per minute
    "/catchment/generate": (20, 3600),  # 20 requests per hour
    "/facilities/": (200, 60),  # 200 requests per minute
}


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware for API endpoints.

    Applies both global and endpoint-specific limits.
    """

    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for health check
        if request.url.path == "/health/":
            return await call_next(request)

        # Get client identifier (IP address or user ID)
        client_id = request.client.host if request.client else "unknown"

        # Check for authenticated user (can be used for user-specific limits)
        # user_id = getattr(request.state, "user_id", None)
        # if user_id:
        #     client_id = f"user:{user_id}"

        # Global rate limit (100 requests per minute per IP)
        global_key = f"rate_limit:global:{client_id}"
        is_limited, rate_info = rate_limiter.is_rate_limited(global_key, 100, 60)

        if is_limited:
            return self._rate_limit_response(rate_info)

        # Endpoint-specific rate limit
        endpoint_path = request.url.path
        if endpoint_path in ENDPOINT_LIMITS:
            max_requests, window = ENDPOINT_LIMITS[endpoint_path]
            endpoint_key = f"rate_limit:{endpoint_path}:{client_id}"
            is_limited, rate_info = rate_limiter.is_rate_limited(
                endpoint_key, max_requests, window
            )

            if is_limited:
                return self._rate_limit_response(rate_info)

        # Add rate limit headers to response
        response = await call_next(request)

        if rate_info:
            response.headers["X-RateLimit-Limit"] = str(rate_info.get("limit", ""))
            response.headers["X-RateLimit-Remaining"] = str(rate_info.get("remaining", ""))
            response.headers["X-RateLimit-Reset"] = str(rate_info.get("reset", ""))

        return response

    def _rate_limit_response(self, rate_info: dict) -> JSONResponse:
        """Return rate limit exceeded response."""
        retry_after = rate_info.get("reset", 0) - int(time.time())

        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={
                "error": "rate_limit_exceeded",
                "message": f"Too many requests. Please try again in {retry_after} seconds.",
                "retry_after": retry_after
            },
            headers={
                "Retry-After": str(retry_after),
                "X-RateLimit-Limit": str(rate_info.get("limit", "")),
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": str(rate_info.get("reset", ""))
            }
        )
