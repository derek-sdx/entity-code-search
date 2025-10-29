"""ICD10CMCode Pydantic model."""

import re

from pydantic import BaseModel, Field, field_validator


class ICD10CMCode(BaseModel):
    """Represents a single ICD-10-CM diagnosis code with its metadata."""

    code: str = Field(..., description="The ICD-10-CM code (e.g., 'E11.9', 'A15.0')")
    description: str = Field(..., description="Official long description of the code")
    is_partial: bool = Field(
        default=False,
        description="Whether this represents a partial code match",
    )

    @field_validator("code")
    @classmethod
    def validate_code_format(cls, v: str) -> str:
        """Validate ICD-10-CM code format."""
        if not v:
            raise ValueError("Code cannot be empty")

        # ICD-10-CM format: Letter followed by 2 digits, optional dot and 1-4 digits
        pattern = r"^[A-Z][0-9]{2}(\.[0-9]{1,4})?$"
        if not re.match(pattern, v.upper()):
            raise ValueError(
                f"Invalid ICD-10-CM code format: '{v}'. "
                "Expected format: A00 or A00.0 (letter + 2 digits, optional dot + 1-4 digits)"
            )

        return v.upper()

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: str) -> str:
        """Validate and clean description."""
        if not v:
            raise ValueError("Description cannot be empty")
        return v.strip()

    def __str__(self) -> str:
        """Return formatted string representation."""
        return f"{self.code} - {self.description}"

    class Config:
        """Pydantic config."""

        frozen = True  # Make immutable
