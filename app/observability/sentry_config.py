"""
Sentry Integration for Error Tracking and Performance Monitoring
"""
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.starlette import StarletteIntegration
from sentry_sdk.integrations.logging import LoggingIntegration
import structlog

from app.config import settings

logger = structlog.get_logger()


def init_sentry():
    """
    Initialize Sentry SDK for error tracking and performance monitoring.

    Only initializes if SENTRY_DSN is configured in settings.
    """
    # Check if SENTRY_DSN is configured (not empty and not a placeholder)
    if not settings.SENTRY_DSN or settings.SENTRY_DSN in ["your-sentry-dsn-here", ""]:
        logger.warning(
            "sentry_not_configured",
            message="SENTRY_DSN not set. Error tracking disabled."
        )
        return

    sentry_sdk.init(
        dsn=settings.SENTRY_DSN,
        environment=settings.ENVIRONMENT,

        # Integrations
        integrations=[
            FastApiIntegration(transaction_style="endpoint"),
            StarletteIntegration(transaction_style="endpoint"),
            LoggingIntegration(
                level=None,  # Capture all logs
                event_level=None  # Send errors as events
            ),
        ],

        # Performance Monitoring
        traces_sample_rate=1.0 if settings.ENVIRONMENT == "development" else 0.1,

        # Error Sampling
        sample_rate=1.0,

        # Release tracking
        release=f"cnpj-analyzer@{getattr(settings, 'VERSION', '2.0.0')}",

        # Additional context
        before_send=before_send_filter,

        # Performance
        profiles_sample_rate=0.1 if settings.ENVIRONMENT == "production" else 0,
    )

    logger.info(
        "sentry_initialized",
        environment=settings.ENVIRONMENT,
        dsn_configured=True
    )


def before_send_filter(event, hint):
    """
    Filter and enrich events before sending to Sentry.

    Args:
        event: Sentry event dict
        hint: Additional context

    Returns:
        Modified event or None to drop the event
    """
    # Ignore validation errors (400s) - too noisy
    if event.get("level") == "info":
        return None

    # Add custom tags
    if "request" in event:
        request_data = event["request"]

        # Extract CNPJ from request if present
        if "data" in request_data:
            try:
                import json
                data = json.loads(request_data["data"])
                if "cnpj" in data:
                    event.setdefault("tags", {})["cnpj"] = data["cnpj"][:8] + "****"  # Mask CNPJ
            except:
                pass

    # Add user context if available
    if "user" in event.get("contexts", {}):
        user = event["contexts"]["user"]
        event.setdefault("tags", {})["user_type"] = user.get("type", "unknown")

    return event


def capture_exception_with_context(exception: Exception, **extra_context):
    """
    Capture exception with additional context.

    Args:
        exception: The exception to capture
        **extra_context: Additional context to attach

    Example:
        capture_exception_with_context(
            exception,
            cnpj="12345678000195",
            analysis_id="abc-123",
            user_id="user-456"
        )
    """
    with sentry_sdk.push_scope() as scope:
        # Add extra context
        for key, value in extra_context.items():
            scope.set_extra(key, value)

        # Capture the exception
        sentry_sdk.capture_exception(exception)

        logger.error(
            "exception_captured_in_sentry",
            exception_type=type(exception).__name__,
            exception_message=str(exception),
            **extra_context
        )


def capture_message(message: str, level: str = "info", **extra_context):
    """
    Capture a message in Sentry.

    Args:
        message: Message to capture
        level: Severity level (debug, info, warning, error, fatal)
        **extra_context: Additional context
    """
    with sentry_sdk.push_scope() as scope:
        for key, value in extra_context.items():
            scope.set_extra(key, value)

        sentry_sdk.capture_message(message, level=level)


def set_user_context(user_id: str, email: str = None, **extra):
    """
    Set user context for all subsequent events.

    Args:
        user_id: User identifier
        email: User email (optional)
        **extra: Additional user properties
    """
    sentry_sdk.set_user({
        "id": user_id,
        "email": email,
        **extra
    })


def add_breadcrumb(message: str, category: str = "default", level: str = "info", **data):
    """
    Add a breadcrumb to track user actions.

    Args:
        message: Breadcrumb message
        category: Category (e.g., "auth", "api", "database")
        level: Severity level
        **data: Additional data
    """
    sentry_sdk.add_breadcrumb(
        message=message,
        category=category,
        level=level,
        data=data
    )
