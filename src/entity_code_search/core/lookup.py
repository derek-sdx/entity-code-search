"""Core lookup functions for code lookups."""

import asyncio

from entity_code_search.adapters.icd10cm import ICD10CMAdapter
from entity_code_search.models.code import ICD10CMCode
from entity_code_search.models.result import LookupResult


async def lookup_code_async(
    code: str | ICD10CMCode,
    *,
    limit: int = 7,
    timeout: float = 30.0,
) -> LookupResult:
    """
    Async function to look up ICD-10-CM codes.

    Args:
        code: The ICD-10-CM code to look up (string or ICD10CMCode model)
        limit: Maximum number of results to return for partial matches (default: 7, max: 500)
        timeout: Request timeout in seconds (default: 30.0)

    Returns:
        LookupResult object containing matched codes and metadata

    Raises:
        ValidationError: If code format is invalid
        CodeNotFoundError: If code doesn't exist in ICD-10-CM
        APITimeoutError: If request exceeds timeout
        APIRateLimitError: If API rate limit exceeded
        APIError: For other API failures

    Examples:
        >>> # Exact match
        >>> result = await lookup_code_async("E11.9")
        >>> print(result.codes[0].description)
        "Type 2 diabetes mellitus without complications"

        >>> # Partial match
        >>> result = await lookup_code_async("A15", limit=5)
        >>> print(f"Found {len(result.codes)} tuberculosis codes")

        >>> # With Pydantic model
        >>> code_model = ICD10CMCode(code="E11.9", description="", is_partial=False)
        >>> result = await lookup_code_async(code_model)
    """
    # Convert ICD10CMCode model to string if needed
    if isinstance(code, ICD10CMCode):
        code_str = code.code
    else:
        code_str = code

    # Use the ICD-10-CM adapter
    async with ICD10CMAdapter(timeout=timeout) as adapter:
        return await adapter.lookup_code(code_str, limit=limit)


def lookup_code(
    code: str | ICD10CMCode,
    *,
    limit: int = 7,
    timeout: float = 30.0,
) -> LookupResult:
    """
    Synchronous wrapper for lookup_code_async.

    This is a convenience function for use in non-async contexts (e.g., simple scripts,
    Jupyter notebooks, Django views). For async frameworks like FastAPI, use
    lookup_code_async directly.

    Args:
        code: The ICD-10-CM code to look up (string or ICD10CMCode model)
        limit: Maximum number of results to return for partial matches (default: 7, max: 500)
        timeout: Request timeout in seconds (default: 30.0)

    Returns:
        LookupResult object containing matched codes and metadata

    Raises:
        ValidationError: If code format is invalid
        CodeNotFoundError: If code doesn't exist in ICD-10-CM
        APITimeoutError: If request exceeds timeout
        APIRateLimitError: If API rate limit exceeded
        APIError: For other API failures

    Examples:
        >>> # Simple synchronous usage (no async/await needed)
        >>> result = lookup_code("E11.9")
        >>> print(result.codes[0].description)
        "Type 2 diabetes mellitus without complications"
    """
    return asyncio.run(lookup_code_async(code, limit=limit, timeout=timeout))


async def validate_code(code: str, timeout: float = 30.0) -> bool:
    """
    Check if a code exists without retrieving full details.

    This is an optimization for validation-only use cases where you only need
    to know if a code is valid, not its full description.

    Args:
        code: The code to validate
        timeout: Request timeout in seconds (default: 30.0)

    Returns:
        True if code exists, False otherwise

    Examples:
        >>> # Async validation
        >>> is_valid = await validate_code("E11.9")
        >>> print(f"Code is {'valid' if is_valid else 'invalid'}")
    """
    async with ICD10CMAdapter(timeout=timeout) as adapter:
        return await adapter.validate_code(code)
