"""
Custom exceptions for CNPJ Analyzer IES
"""


class CNPJAnalyzerError(Exception):
    """Base exception for CNPJ Analyzer"""

    pass


class InvalidCNPJError(CNPJAnalyzerError):
    """Raised when CNPJ format is invalid"""

    pass


class ExternalAPIError(CNPJAnalyzerError):
    """Raised when external API calls fail"""

    def __init__(self, message: str, api_name: str, status_code: int | None = None):
        self.api_name = api_name
        self.status_code = status_code
        super().__init__(message)


class RateLimitError(CNPJAnalyzerError):
    """Raised when API rate limit is exceeded"""

    def __init__(self, message: str, retry_after: int | None = None):
        self.retry_after = retry_after
        super().__init__(message)


class CircuitBreakerOpenError(CNPJAnalyzerError):
    """Raised when circuit breaker is open (service unavailable)"""

    def __init__(self, message: str, reset_timeout: int):
        self.reset_timeout = reset_timeout
        super().__init__(message)


class AnalysisTimeoutError(CNPJAnalyzerError):
    """Raised when analysis exceeds timeout"""

    pass


class DataValidationError(CNPJAnalyzerError):
    """Raised when data validation fails"""

    pass
