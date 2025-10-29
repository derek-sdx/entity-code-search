"""Base adapter protocol for code set adapters."""

from typing import Protocol

from entity_code_search.models.result import LookupResult


class CodeSetAdapter(Protocol):
    """Interface for code set adapters (e.g., ICD-10-CM, CPT, LOINC)."""

    async def lookup_code(self, code: str, limit: int = 7) -> LookupResult:
        """
        Look up exact or partial code.

        Args:
            code: The code to look up (e.g., "E11.9" or "A15")
            limit: Maximum number of results to return (default: 7, max: 500)

        Returns:
            LookupResult with matches

        Raises:
            CodeNotFoundError: If code doesn't exist or is invalid
            APIError: If upstream API fails
            APITimeoutError: If request times out
            ValidationError: If input is invalid
        """
        ...

    async def validate_code(self, code: str) -> bool:
        """
        Check if code exists (optimization for validation-only use case).

        Args:
            code: The code to validate

        Returns:
            True if code exists, False otherwise
        """
        ...
