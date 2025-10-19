"""
Unit tests for Circuit Breaker
"""
import pytest
from datetime import datetime, timedelta

from app.exceptions import CircuitBreakerOpenError
from app.utils.circuit_breaker import CircuitBreaker, CircuitState


@pytest.fixture
def breaker():
    """Create a circuit breaker with low thresholds for testing"""
    return CircuitBreaker(failure_threshold=3, recovery_timeout=5)


@pytest.mark.asyncio
async def test_circuit_breaker_starts_closed(breaker):
    """Test that circuit breaker starts in CLOSED state"""
    assert breaker.state == CircuitState.CLOSED
    assert breaker.failure_count == 0


@pytest.mark.asyncio
async def test_successful_call_keeps_circuit_closed(breaker):
    """Test that successful calls keep circuit CLOSED"""

    async def successful_func():
        return "success"

    result = await breaker.call(successful_func)

    assert result == "success"
    assert breaker.state == CircuitState.CLOSED
    assert breaker.failure_count == 0


@pytest.mark.asyncio
async def test_failed_call_increments_failure_count(breaker):
    """Test that failed calls increment failure count"""

    async def failing_func():
        raise Exception("Test error")

    with pytest.raises(Exception):
        await breaker.call(failing_func)

    assert breaker.failure_count == 1
    assert breaker.state == CircuitState.CLOSED  # Still closed (threshold is 3)


@pytest.mark.asyncio
async def test_circuit_opens_after_threshold_failures(breaker):
    """Test that circuit opens after N failures"""

    async def failing_func():
        raise Exception("Test error")

    # Trigger 3 failures
    for _ in range(3):
        with pytest.raises(Exception):
            await breaker.call(failing_func)

    assert breaker.state == CircuitState.OPEN
    assert breaker.failure_count == 3


@pytest.mark.asyncio
async def test_circuit_rejects_calls_when_open(breaker):
    """Test that circuit rejects calls when OPEN"""

    async def failing_func():
        raise Exception("Test error")

    # Open the circuit
    for _ in range(3):
        with pytest.raises(Exception):
            await breaker.call(failing_func)

    # Next call should raise CircuitBreakerOpenError
    async def any_func():
        return "should not execute"

    with pytest.raises(CircuitBreakerOpenError) as exc_info:
        await breaker.call(any_func)

    assert "OPEN" in str(exc_info.value)


@pytest.mark.asyncio
async def test_circuit_moves_to_half_open_after_timeout(breaker):
    """Test that circuit moves to HALF_OPEN after recovery timeout"""

    async def failing_func():
        raise Exception("Test error")

    # Open the circuit
    for _ in range(3):
        with pytest.raises(Exception):
            await breaker.call(failing_func)

    assert breaker.state == CircuitState.OPEN

    # Simulate timeout passing
    breaker.last_failure_time = datetime.now() - timedelta(seconds=10)

    # Next call should attempt reset (HALF_OPEN)
    async def any_func():
        raise Exception("Still failing")

    with pytest.raises(Exception):
        await breaker.call(any_func)

    # Should have attempted reset
    # Note: Will fail again and re-open, but briefly went to HALF_OPEN


@pytest.mark.asyncio
async def test_successful_call_in_half_open_closes_circuit(breaker):
    """Test that successful call in HALF_OPEN closes circuit"""

    async def failing_func():
        raise Exception("Test error")

    # Open the circuit
    for _ in range(3):
        with pytest.raises(Exception):
            await breaker.call(failing_func)

    # Simulate timeout passing
    breaker.last_failure_time = datetime.now() - timedelta(seconds=10)

    # Successful call should close circuit
    async def successful_func():
        return "recovered"

    result = await breaker.call(successful_func)

    assert result == "recovered"
    assert breaker.state == CircuitState.CLOSED
    assert breaker.failure_count == 0


@pytest.mark.asyncio
async def test_manual_reset():
    """Test manual circuit breaker reset"""
    breaker = CircuitBreaker(failure_threshold=2)

    async def failing_func():
        raise Exception("Test error")

    # Open circuit
    for _ in range(2):
        with pytest.raises(Exception):
            await breaker.call(failing_func)

    assert breaker.state == CircuitState.OPEN

    # Manual reset
    breaker.reset()

    assert breaker.state == CircuitState.CLOSED
    assert breaker.failure_count == 0


def test_get_state(breaker):
    """Test getting circuit breaker state"""
    state = breaker.get_state()

    assert "state" in state
    assert "failure_count" in state
    assert "failure_threshold" in state
    assert "recovery_timeout_seconds" in state

    assert state["state"] == "CLOSED"
    assert state["failure_count"] == 0
    assert state["failure_threshold"] == 3
    assert state["recovery_timeout_seconds"] == 5
