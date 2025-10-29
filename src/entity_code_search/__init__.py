"""Entity Code Search - ICD-10-CM code lookup library."""

from entity_code_search.core.exceptions import (
    APIError,
    APIRateLimitError,
    APITimeoutError,
    CodeNotFoundError,
    EntityCodeSearchError,
    ValidationError,
)
from entity_code_search.core.lookup import lookup_code, lookup_code_async, validate_code
from entity_code_search.models.code import ICD10CMCode
from entity_code_search.models.result import LookupResult

__version__ = "0.1.0"

__all__ = [
    # Main functions
    "lookup_code",
    "lookup_code_async",
    "validate_code",
    # Models
    "ICD10CMCode",
    "LookupResult",
    # Exceptions
    "EntityCodeSearchError",
    "CodeNotFoundError",
    "APIError",
    "APITimeoutError",
    "APIRateLimitError",
    "ValidationError",
]
