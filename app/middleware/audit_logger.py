"""
Audit logging middleware for security and compliance.
"""
import time
import logging
import json
from datetime import datetime
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from app.utils.auth import decode_token

logger = logging.getLogger("audit")


class AuditLoggerMiddleware(BaseHTTPMiddleware):
    """
    Middleware to log all API requests and responses for security audit.

    Logs:
    - Timestamp
    - User ID (if authenticated)
    - Client ID
    - IP address
    - User agent
    - HTTP method and path
    - Query parameters
    - Response status code
    - Response time
    """

    async def dispatch(self, request: Request, call_next):
        # Start timer
        start_time = time.time()

        # Extract request information
        method = request.method
        path = request.url.path
        query_params = dict(request.query_params)
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")

        # Try to extract user info from token
        user_id = None
        client_id = None
        try:
            auth_header = request.headers.get("authorization", "")
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
                payload = decode_token(token)
                user_id = payload.get("sub")
                client_id = payload.get("client_id")
        except Exception:
            pass  # Not authenticated or invalid token

        # Process request
        response: Response = await call_next(request)

        # Calculate response time
        response_time_ms = (time.time() - start_time) * 1000

        # Create audit log entry
        audit_entry = {
            "timestamp": datetime.utcnow().isoformat() + 'Z',
            "user_id": user_id,
            "client_id": client_id,
            "ip_address": client_ip,
            "user_agent": user_agent,
            "method": method,
            "path": path,
            "query_params": query_params,
            "status_code": response.status_code,
            "response_time_ms": round(response_time_ms, 2)
        }

        # Log sensitive operations
        if self._is_sensitive_operation(method, path):
            logger.info(f"AUDIT: {json.dumps(audit_entry)}")

        # Log all failed requests (4xx, 5xx)
        if response.status_code >= 400:
            logger.warning(f"AUDIT_ERROR: {json.dumps(audit_entry)}")

        # Add response time header
        response.headers["X-Response-Time"] = f"{response_time_ms:.2f}ms"

        return response

    def _is_sensitive_operation(self, method: str, path: str) -> bool:
        """Determine if operation should be logged."""
        # Always log authentication operations
        if path.startswith("/auth/"):
            return True

        # Log all write operations
        if method in ["POST", "PUT", "DELETE", "PATCH"]:
            return True

        # Log data queries
        if "/query" in path:
            return True

        # Log file uploads
        if "/upload" in path:
            return True

        return False
