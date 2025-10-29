"""LookupResult Pydantic model."""

from typing import Literal

from pydantic import BaseModel, Field

from .code import ICD10CMCode


class LookupResult(BaseModel):
    """Represents the outcome of a code lookup operation."""

    query: str = Field(
        ..., description="The original search query (input code or term)"
    )
    codes: list[ICD10CMCode] = Field(
        default_factory=list,
        description="List of matching codes (empty if no matches)",
    )
    total_count: int = Field(
        ...,
        ge=0,
        description="Total number of matches available (may be > len(codes) if limited)",
    )
    match_type: Literal["exact", "partial", "none"] = Field(
        ...,
        description="Type of match: exact (1 code), partial (multiple codes), or none",
    )
    source: str = Field(
        default="clinical_tables",
        description="Data source identifier",
    )

    @property
    def has_results(self) -> bool:
        """Whether any codes were found."""
        return len(self.codes) > 0

    @property
    def is_exact_match(self) -> bool:
        """Whether exactly one code matched."""
        return self.match_type == "exact"

    def first(self) -> ICD10CMCode | None:
        """Return first code or None if empty."""
        return self.codes[0] if self.codes else None

    class Config:
        """Pydantic config."""

        frozen = True  # Make immutable
