"""
Circuit Breaker Pattern Implementation
Prevents cascading failures by stopping requests to failing services
"""
import asyncio
from datetime import datetime, timedelta
from enum import Enum
from typing import Callable

import structlog

logger = structlog.get_logger()


class CircuitState(str, Enum):
    """Circuit breaker states"""

    CLOSED = "CLOSED"  # Normal operation
    OPEN = "OPEN"  # Failing - reject all requests
    HALF_OPEN = "HALF_OPEN"  # Testing if service recovered


class CircuitBreaker:
    """
    Circuit Breaker to prevent cascading failures.

    Opens circuit after N consecutive failures.
    Closes circuit after successful request in HALF_OPEN state.

    Args:
        failure_threshold: Number of consecutive failures before opening (default: 3)
        recovery_timeout: Seconds before trying again after opening (default: 300 = 5min)
        expected_exception: Exception type to count as failure (default: Exception)
    """

    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout: int = 300,
        expected_exception: type[Exception] = Exception,
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception

        self.failure_count = 0
        self.last_failure_time: datetime | None = None
        self.state = CircuitState.CLOSED

        self.logger = logger.bind(circuit_breaker=self.__class__.__name__)

    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to try resetting"""
        if self.state != CircuitState.OPEN:
            return False

        if not self.last_failure_time:
            return True

        elapsed = (datetime.now() - self.last_failure_time).total_seconds()
        return elapsed >= self.recovery_timeout

    def _record_success(self):
        """Record successful call"""
        self.failure_count = 0
        if self.state != CircuitState.CLOSED:
            self.logger.info(
                "circuit_closed",
                previous_state=self.state.value,
            )
            self.state = CircuitState.CLOSED

    def _record_failure(self):
        """Record failed call"""
        self.failure_count += 1
        self.last_failure_time = datetime.now()

        if self.failure_count >= self.failure_threshold:
            if self.state != CircuitState.OPEN:
                self.logger.warning(
                    "circuit_opened",
                    failure_count=self.failure_count,
                    recovery_timeout=self.recovery_timeout,
                )
                self.state = CircuitState.OPEN

    async def call(self, func: Callable, *args, **kwargs):
        """
        Execute function through circuit breaker.

        Args:
            func: Async function to execute
            *args: Positional arguments for func
            **kwargs: Keyword arguments for func

        Returns:
            Result from func

        Raises:
            CircuitBreakerOpenError: If circuit is open
            Exception: Original exception from func

        Example:
            >>> breaker = CircuitBreaker(failure_threshold=3)
            >>> result = await breaker.call(my_async_func, arg1, arg2)
        """
        from app.exceptions import CircuitBreakerOpenError

        # Check if should attempt reset
        if self._should_attempt_reset():
            self.logger.info("circuit_half_open", attempting_reset=True)
            self.state = CircuitState.HALF_OPEN

        # Reject if circuit is open
        if self.state == CircuitState.OPEN:
            time_until_reset = self.recovery_timeout
            if self.last_failure_time:
                elapsed = (datetime.now() - self.last_failure_time).total_seconds()
                time_until_reset = max(0, self.recovery_timeout - int(elapsed))

            raise CircuitBreakerOpenError(
                f"Circuit breaker is OPEN. Retry in {time_until_reset}s",
                reset_timeout=time_until_reset,
            )

        # Attempt call
        try:
            result = await func(*args, **kwargs)
            self._record_success()
            return result
        except self.expected_exception as e:
            self._record_failure()
            raise

    def reset(self):
        """Manually reset circuit breaker"""
        self.logger.info("circuit_manually_reset", previous_state=self.state.value)
        self.failure_count = 0
        self.last_failure_time = None
        self.state = CircuitState.CLOSED

    def get_state(self) -> dict:
        """Get current circuit breaker state"""
        return {
            "state": self.state.value,
            "failure_count": self.failure_count,
            "failure_threshold": self.failure_threshold,
            "last_failure_time": (
                self.last_failure_time.isoformat() if self.last_failure_time else None
            ),
            "recovery_timeout_seconds": self.recovery_timeout,
        }
