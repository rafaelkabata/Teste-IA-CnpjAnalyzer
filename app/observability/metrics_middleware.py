"""
Metrics Middleware for Request Tracking and Performance Monitoring
"""
import time
import uuid
import logging
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import structlog

logger = structlog.get_logger()


class MetricsMiddleware(BaseHTTPMiddleware):
    """
    Middleware to track request metrics and performance.

    Tracks:
    - Request duration
    - Status codes
    - Error rates
    - Endpoint usage
    - User agents
    - IP addresses (anonymized)
    """

    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.requests_total = 0
        self.requests_by_endpoint = {}
        self.requests_by_status = {}

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process each request and collect metrics."""

        # Generate request ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id

        # Start timer
        start_time = time.time()

        # Extract request info
        method = request.method
        path = request.url.path
        client_host = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")

        # Log request start
        logger.info(
            "request_started",
            request_id=request_id,
            method=method,
            path=path,
            client_ip=anonymize_ip(client_host),
            user_agent=user_agent[:50]  # Truncate
        )

        # Process request
        response = None
        error = None

        try:
            response = await call_next(request)
            status_code = response.status_code

        except Exception as e:
            error = e
            status_code = 500

            logger.error(
                "request_failed",
                request_id=request_id,
                method=method,
                path=path,
                error_type=type(e).__name__,
                error_message=str(e),
                exc_info=True
            )

            # Re-raise to be handled by exception handlers
            raise

        finally:
            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000

            # Update metrics
            self.requests_total += 1

            endpoint_key = f"{method} {path}"
            self.requests_by_endpoint[endpoint_key] = self.requests_by_endpoint.get(endpoint_key, 0) + 1
            self.requests_by_status[status_code] = self.requests_by_status.get(status_code, 0) + 1

            # Log request completion
            log_level = logging.INFO
            if status_code >= 500:
                log_level = logging.ERROR
            elif status_code >= 400:
                log_level = logging.WARNING

            logger.log(
                log_level,
                "request_completed",
                request_id=request_id,
                method=method,
                path=path,
                status_code=status_code,
                duration_ms=round(duration_ms, 2),
                client_ip=anonymize_ip(client_host),
                error=error is not None
            )

            # Add performance warning for slow requests
            if duration_ms > 5000:  # 5 seconds
                logger.warning(
                    "slow_request_detected",
                    request_id=request_id,
                    method=method,
                    path=path,
                    duration_ms=round(duration_ms, 2),
                    threshold_ms=5000
                )

        # Add custom headers to response
        if response:
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Response-Time"] = f"{round(duration_ms, 2)}ms"

        return response

    def get_metrics(self) -> dict:
        """
        Get current metrics summary.

        Returns:
            Dict with metrics
        """
        return {
            "requests_total": self.requests_total,
            "requests_by_endpoint": dict(sorted(
                self.requests_by_endpoint.items(),
                key=lambda x: x[1],
                reverse=True
            )[:10]),  # Top 10 endpoints
            "requests_by_status": self.requests_by_status,
            "error_rate": (
                (self.requests_by_status.get(500, 0) +
                 self.requests_by_status.get(502, 0) +
                 self.requests_by_status.get(503, 0) +
                 self.requests_by_status.get(504, 0)) /
                max(self.requests_total, 1) * 100
            ),
            "client_error_rate": (
                sum(count for status, count in self.requests_by_status.items() if 400 <= status < 500) /
                max(self.requests_total, 1) * 100
            )
        }


def anonymize_ip(ip: str) -> str:
    """
    Anonymize IP address for privacy (GDPR/LGPD compliance).

    Args:
        ip: IP address

    Returns:
        Anonymized IP (last octet replaced with 0)

    Example:
        192.168.1.100 -> 192.168.1.0
    """
    if not ip or ip == "unknown":
        return "unknown"

    try:
        parts = ip.split(".")
        if len(parts) == 4:
            # IPv4
            parts[-1] = "0"
            return ".".join(parts)
        else:
            # IPv6 or other - just mask last part
            return ip.rsplit(":", 1)[0] + ":0000"
    except:
        return "unknown"
