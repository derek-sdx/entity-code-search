"""ICD-10-CM adapter implementation."""

from entity_code_search.adapters.clinical_tables_client import ClinicalTablesClient
from entity_code_search.core.exceptions import CodeNotFoundError
from entity_code_search.models.code import ICD10CMCode
from entity_code_search.models.result import LookupResult


class ICD10CMAdapter:
    """Adapter for ICD-10-CM code lookups using Clinical Tables API."""

    def __init__(self, timeout: float = 30.0) -> None:
        """
        Initialize adapter.

        Args:
            timeout: Request timeout in seconds (default: 30)
        """
        self.client = ClinicalTablesClient(timeout=timeout)

    async def close(self) -> None:
        """Close the adapter and underlying client."""
        await self.client.close()

    async def __aenter__(self) -> "ICD10CMAdapter":
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:  # type: ignore
        """Async context manager exit."""
        await self.close()

    async def lookup_code(self, code: str, limit: int = 7) -> LookupResult:
        """
        Look up exact or partial ICD-10-CM code.

        Args:
            code: The code to look up (e.g., "E11.9" or "A15")
            limit: Maximum number of results to return (default: 7, max: 500)

        Returns:
            LookupResult with matches

        Raises:
            CodeNotFoundError: If code doesn't exist or no matches found
            APIError: If upstream API fails
            APITimeoutError: If request times out
            ValidationError: If input is invalid
        """
        # Clean input
        code = code.strip().upper()

        if not code:
            raise CodeNotFoundError(code="", message="Code cannot be empty")

        # Query the API
        response = await self.client.search(terms=code, max_list=limit)

        # No results found
        if response.total_count == 0 or not response.codes:
            raise CodeNotFoundError(
                code=code,
                message=f"Code '{code}' not found in ICD-10-CM database",
            )

        # Parse results into ICD10CMCode objects
        codes = []
        for display_string in response.display_strings:
            if len(display_string) >= 2:
                code_value = display_string[0]
                description = display_string[1]

                # Determine if this is a partial match
                # Exact match: the input code matches exactly (ignoring case/whitespace)
                is_partial = code_value.upper() != code.upper()

                codes.append(
                    ICD10CMCode(
                        code=code_value,
                        description=description,
                        is_partial=is_partial,
                    )
                )

        # Determine match type
        if len(codes) == 1 and not codes[0].is_partial:
            match_type = "exact"
        elif len(codes) > 0:
            match_type = "partial"
        else:
            match_type = "none"

        return LookupResult(
            query=code,
            codes=codes,
            total_count=response.total_count,
            match_type=match_type,
            source="clinical_tables",
        )

    async def validate_code(self, code: str) -> bool:
        """
        Check if code exists (optimization for validation-only use case).

        Args:
            code: The code to validate

        Returns:
            True if code exists, False otherwise
        """
        try:
            await self.lookup_code(code, limit=1)
            return True
        except CodeNotFoundError:
            return False
