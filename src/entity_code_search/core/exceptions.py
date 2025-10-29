"""Custom exceptions for entity_code_search library."""

from typing import Any


class EntityCodeSearchError(Exception):
    """Base exception for all entity_code_search library errors."""

    pass


class CodeNotFoundError(EntityCodeSearchError):
    """Raised when a code doesn't exist or is invalid."""

    def __init__(self, code: str, message: str | None = None) -> None:
        self.code = code
        self.message = message or f"Code '{code}' not found"
        super().__init__(self.message)


class APIError(EntityCodeSearchError):
    """Raised for upstream API failures."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        source: str = "clinical_tables",
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.source = source
        super().__init__(message)


class APITimeoutError(APIError):
    """Raised when request times out."""

    pass


class APIRateLimitError(APIError):
    """Raised when rate limit is exceeded (HTTP 429)."""

    pass


class ValidationError(EntityCodeSearchError):
    """Raised for input validation failures."""

    def __init__(self, field: str, value: Any, message: str) -> None:
        self.field = field
        self.value = value
        self.message = message
        super().__init__(message)
