"""HTTP client for Clinical Tables API with retry logic."""

import httpx
from pydantic import BaseModel
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from entity_code_search.core.exceptions import (
    APIError,
    APIRateLimitError,
    APITimeoutError,
)


class ClinicalTablesResponse(BaseModel):
    """Internal model for parsing Clinical Tables API responses."""

    total_count: int
    codes: list[str]
    extra_fields: dict | None
    display_strings: list[list[str]]

    @classmethod
    def from_api_response(cls, response_data: list) -> "ClinicalTablesResponse":
        """
        Parse Clinical Tables API response.

        API returns array: [total_count, codes_array, extra_fields, display_strings]

        Example:
            [7, ["A15.0", "A15.4"], null, [["A15.0", "Tuberculosis of lung"], ...]]
        """
        if not isinstance(response_data, list) or len(response_data) < 4:
            raise ValueError(f"Invalid API response format: {response_data}")

        return cls(
            total_count=response_data[0],
            codes=response_data[1],
            extra_fields=response_data[2],
            display_strings=response_data[3],
        )


class ClinicalTablesClient:
    """HTTP client for Clinical Tables API."""

    BASE_URL = "https://clinicaltables.nlm.nih.gov/api/icd10cm/v3/search"

    def __init__(self, timeout: float = 30.0) -> None:
        """
        Initialize client.

        Args:
            timeout: Request timeout in seconds (default: 30)
        """
        self.timeout = timeout
        self._client = httpx.AsyncClient(timeout=timeout)

    async def close(self) -> None:
        """Close the HTTP client."""
        await self._client.aclose()

    async def __aenter__(self) -> "ClinicalTablesClient":
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:  # type: ignore
        """Async context manager exit."""
        await self.close()

    @retry(
        retry=retry_if_exception_type((httpx.TimeoutException, httpx.NetworkError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=4),
    )
    async def search(self, terms: str, max_list: int = 7) -> ClinicalTablesResponse:
        """
        Search for ICD-10-CM codes.

        Args:
            terms: Search terms (code or keyword)
            max_list: Maximum results to return (default: 7, max: 500)

        Returns:
            Parsed API response

        Raises:
            APITimeoutError: Request timed out
            APIRateLimitError: Rate limit exceeded (429)
            APIError: Other API failures
        """
        if max_list < 1 or max_list > 500:
            raise ValueError(f"max_list must be between 1 and 500, got {max_list}")

        params = {
            "terms": terms,
            "sf": "code,name",  # Search fields
            "df": "code,name",  # Display fields
            "maxList": max_list,
        }

        try:
            response = await self._client.get(self.BASE_URL, params=params)

            # Handle rate limiting
            if response.status_code == 429:
                raise APIRateLimitError(
                    message="API rate limit exceeded. Please wait before retrying.",
                    status_code=429,
                )

            # Handle other HTTP errors
            if response.status_code >= 400:
                raise APIError(
                    message=f"API request failed: {response.status_code} {response.reason_phrase}",
                    status_code=response.status_code,
                )

            response.raise_for_status()

            # Parse JSON response
            data = response.json()
            return ClinicalTablesResponse.from_api_response(data)

        except httpx.TimeoutException as e:
            raise APITimeoutError(
                message=f"Request timed out after {self.timeout}s",
                status_code=None,
            ) from e
        except httpx.HTTPStatusError as e:
            raise APIError(
                message=f"HTTP error: {e.response.status_code}",
                status_code=e.response.status_code,
            ) from e
        except httpx.NetworkError as e:
            raise APIError(
                message=f"Network error: {str(e)}",
                status_code=None,
            ) from e
        except (ValueError, KeyError) as e:
            raise APIError(
                message=f"Failed to parse API response: {str(e)}",
                status_code=None,
            ) from e
