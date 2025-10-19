"""
Health Check and Monitoring Endpoints
"""
import time
import psutil
import platform
from datetime import datetime
from fastapi import APIRouter, Depends
from typing import Dict, Any
import structlog

from app.config import settings

logger = structlog.get_logger()
router = APIRouter()

# Track application start time
APP_START_TIME = time.time()


@router.get(
    "/health",
    tags=["monitoring"],
    summary="Basic Health Check",
    description="Returns OK if the application is running",
)
async def health_check():
    """
    Basic health check endpoint.

    Returns:
        Simple OK status
    """
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


@router.get(
    "/health/detailed",
    tags=["monitoring"],
    summary="Detailed Health Check",
    description="Returns detailed health information including dependencies",
)
async def detailed_health_check():
    """
    Detailed health check with dependency status.

    Returns:
        Detailed health information
    """
    uptime_seconds = time.time() - APP_START_TIME

    health_info = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "uptime_seconds": round(uptime_seconds, 2),
        "uptime_human": format_uptime(uptime_seconds),
        "environment": settings.ENVIRONMENT,
        "version": "2.0.0",  # Updated version
        "dependencies": await check_dependencies(),
        "system": get_system_info(),
    }

    # Determine overall status
    dep_statuses = [dep["status"] for dep in health_info["dependencies"].values()]
    if "unhealthy" in dep_statuses:
        health_info["status"] = "unhealthy"
    elif "degraded" in dep_statuses:
        health_info["status"] = "degraded"

    return health_info


@router.get(
    "/metrics",
    tags=["monitoring"],
    summary="Application Metrics",
    description="Returns application metrics for monitoring",
)
async def get_metrics():
    """
    Get application metrics.

    Returns:
        Application metrics including request counts, errors, etc.
    """
    from app.main import app

    metrics = {}

    # Get middleware metrics if available
    for middleware in app.user_middleware:
        if hasattr(middleware, "cls") and middleware.cls.__name__ == "MetricsMiddleware":
            metrics_middleware = middleware.kwargs.get("instance")
            if metrics_middleware and hasattr(metrics_middleware, "get_metrics"):
                metrics = metrics_middleware.get_metrics()
                break

    # Add system metrics
    disk_path = "/" if platform.system() != "Windows" else "C:\\"
    metrics["system"] = {
        "cpu_percent": psutil.cpu_percent(interval=0.1),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage(disk_path).percent,
    }

    # Add custom metrics
    metrics["uptime_seconds"] = round(time.time() - APP_START_TIME, 2)

    return metrics


async def check_dependencies() -> Dict[str, Any]:
    """
    Check status of all external dependencies.

    Returns:
        Dict with status of each dependency
    """
    dependencies = {}

    # Check API CNPJ
    try:
        import httpx
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(f"{settings.API_CNPJ_BASE_URL}/health", timeout=5)
            dependencies["api_cnpj"] = {
                "status": "healthy" if response.status_code < 500 else "degraded",
                "url": settings.API_CNPJ_BASE_URL,
                "response_time_ms": round(response.elapsed.total_seconds() * 1000, 2)
            }
    except Exception as e:
        dependencies["api_cnpj"] = {
            "status": "unhealthy",
            "url": settings.API_CNPJ_BASE_URL,
            "error": str(e)
        }

    # Check Sentry
    dependencies["sentry"] = {
        "status": "healthy" if settings.SENTRY_DSN else "disabled",
        "configured": bool(settings.SENTRY_DSN)
    }

    # Check LLM APIs
    dependencies["llm"] = {
        "status": "healthy" if (settings.ANTHROPIC_API_KEY or settings.OPENAI_API_KEY) else "disabled",
        "configured": {
            "anthropic": bool(settings.ANTHROPIC_API_KEY),
            "openai": bool(settings.OPENAI_API_KEY)
        }
    }

    return dependencies


def get_system_info() -> Dict[str, Any]:
    """
    Get system resource information.

    Returns:
        System info dict
    """
    try:
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()

        # Determine disk path based on OS
        disk_path = "/" if platform.system() != "Windows" else "C:\\"
        disk = psutil.disk_usage(disk_path)

        return {
            "cpu": {
                "percent": cpu_percent,
                "count": psutil.cpu_count(),
            },
            "memory": {
                "total_mb": round(memory.total / (1024 * 1024), 2),
                "available_mb": round(memory.available / (1024 * 1024), 2),
                "percent": memory.percent,
            },
            "disk": {
                "total_gb": round(disk.total / (1024 ** 3), 2),
                "free_gb": round(disk.free / (1024 ** 3), 2),
                "percent": disk.percent,
            }
        }
    except Exception as e:
        logger.warning("system_info_error", error=str(e))
        return {"error": "Unable to retrieve system info"}


def format_uptime(seconds: float) -> str:
    """
    Format uptime in human-readable format.

    Args:
        seconds: Uptime in seconds

    Returns:
        Human-readable uptime (e.g., "2d 5h 30m")
    """
    days = int(seconds // 86400)
    hours = int((seconds % 86400) // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if secs > 0 or not parts:
        parts.append(f"{secs}s")

    return " ".join(parts)
