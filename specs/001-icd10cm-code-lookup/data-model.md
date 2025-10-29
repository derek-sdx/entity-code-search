# Data Model: ICD-10-CM Code Lookup

**Feature**: 001-icd10cm-code-lookup  
**Date**: 2025-10-29  
**Purpose**: Define data structures and their relationships

## Overview

This feature uses Pydantic v2 models for data validation and serialization. All models are defined in `src/entity_code_search/models/` and exported via the public API.

## Core Entities

### ICD10CMCode

Represents a single ICD-10-CM diagnosis code with its metadata.

**Location**: `src/entity_code_search/models/code.py`

**Fields**:
- `code: str` - The ICD-10-CM code (e.g., "E11.9", "A15.0")
  - Format: 3-7 characters, alphanumeric with optional dot
  - Validation: Regex pattern `^[A-Z][0-9]{2}(\.[0-9]{1,4})?$`
- `description: str` - Official long description of the code
  - Example: "Type 2 diabetes mellitus without complications"
- `is_partial: bool = False` - Whether this represents a partial code match
  - `True` for searches like "A15" that match multiple codes
  - `False` for exact matches like "E11.9"

**Validation Rules**:
- `code` cannot be empty
- `code` must match ICD-10-CM format
- `description` cannot be empty
- `description` must be stripped of leading/trailing whitespace

**Methods**:
- `__str__() -> str`: Returns formatted string "`code` - `description`"
- `to_dict() -> dict`: Serializes to dictionary
- `model_dump_json() -> str`: Serializes to JSON (Pydantic v2 method)

**Example**:
```python
code = ICD10CMCode(
    code="E11.9",
    description="Type 2 diabetes mellitus without complications",
    is_partial=False
)
```

---

### LookupResult

Represents the outcome of a code lookup operation.

**Location**: `src/entity_code_search/models/result.py`

**Fields**:
- `query: str` - The original search query (input code or term)
- `codes: list[ICD10CMCode]` - List of matching codes
  - Empty list if no matches found
  - Single item for exact matches
  - Multiple items for partial matches
- `total_count: int` - Total number of matches available (may be > len(codes) if limited)
- `match_type: Literal["exact", "partial", "none"]` - Type of match
  - `"exact"`: Single exact code match
  - `"partial"`: Multiple codes matching prefix
  - `"none"`: No codes found
- `source: str = "clinical_tables"` - Data source identifier

**Computed Properties**:
- `has_results: bool` - Whether any codes were found (`len(codes) > 0`)
- `is_exact_match: bool` - Whether exactly one code matched (`match_type == "exact"`)

**Methods**:
- `first() -> ICD10CMCode | None`: Returns first code or None if empty
- `to_dict() -> dict`: Serializes to dictionary
- `model_dump_json() -> str`: Serializes to JSON

**Example**:
```python
result = LookupResult(
    query="E11.9",
    codes=[ICD10CMCode(code="E11.9", description="...", is_partial=False)],
    total_count=1,
    match_type="exact",
    source="clinical_tables"
)
```

---

### CodeSetAdapter (Protocol)

Interface for code set adapters (not a Pydantic model).

**Location**: `src/entity_code_search/adapters/base.py`

**Methods**:
- `async def lookup_code(code: str, limit: int = 7) -> LookupResult`
  - Look up exact or partial code
  - Returns LookupResult with matches
- `async def validate_code(code: str) -> bool`
  - Check if code exists (optimization for validation-only)
  - Returns True/False

**Implementations**:
- `ICD10CMAdapter` - Clinical Tables API adapter

---

## Supporting Types

### ClinicalTablesResponse

Internal model for parsing Clinical Tables API responses.

**Location**: `src/entity_code_search/adapters/clinical_tables_client.py`

**Fields**:
- `total_count: int` - Total results available (index 0 of API response)
- `codes: list[str]` - Array of code strings (index 1)
- `extra_fields: dict | None` - Extra data hash (index 2, usually null)
- `display_strings: list[list[str]]` - Display string arrays (index 3)

**Purpose**: Type-safe parsing of API's array-based response format

**Example API Response**:
```json
[
  7,
  ["A15.0", "A15.4", "A15.5"],
  null,
  [
    ["A15.0", "Tuberculosis of lung"],
    ["A15.4", "Tuberculosis of intrathoracic lymph nodes"],
    ["A15.5", "Tuberculosis of larynx, trachea and bronchus"]
  ]
]
```

---

## Exception Hierarchy

Custom exceptions for error handling (not Pydantic models).

**Location**: `src/entity_code_search/core/exceptions.py`

### Base Exception
- `EntityCodeSearchError(Exception)` - Base for all custom exceptions

### Specific Exceptions
- `CodeNotFoundError(EntityCodeSearchError)` - Code doesn't exist or is invalid
  - Attributes: `code: str`, `message: str`
- `APIError(EntityCodeSearchError)` - Upstream API failure
  - Attributes: `status_code: int | None`, `message: str`, `source: str`
- `APITimeoutError(APIError)` - Request timed out
- `APIRateLimitError(APIError)` - Rate limit exceeded (429)
- `ValidationError(EntityCodeSearchError)` - Input validation failed
  - Attributes: `field: str`, `value: Any`, `message: str`

---

## Relationships

```
┌─────────────────┐
│  User Input     │
│  (str or model) │
└────────┬────────┘
         │
         v
┌─────────────────┐
│  lookup_code()  │  (public API)
└────────┬────────┘
         │
         v
┌─────────────────┐
│ ICD10CMAdapter  │  (implements CodeSetAdapter)
└────────┬────────┘
         │
         v
┌──────────────────────┐
│ ClinicalTablesClient │  (HTTP client)
└────────┬─────────────┘
         │
         v
┌──────────────────────┐
│ ClinicalTablesAPI    │  (external)
└────────┬─────────────┘
         │
         v
┌──────────────────────┐
│ ClinicalTablesResponse│ (parse response)
└────────┬─────────────┘
         │
         v
┌─────────────────┐
│ ICD10CMCode(s)  │  (domain model)
└────────┬────────┘
         │
         v
┌─────────────────┐
│  LookupResult   │  (return to user)
└─────────────────┘
```

## State Transitions

### Lookup Operation States

1. **Initial**: User provides input (string or Pydantic model)
2. **Validated**: Input is validated and converted to search string
3. **Querying**: HTTP request sent to Clinical Tables API
4. **Parsing**: API response parsed into `ClinicalTablesResponse`
5. **Mapped**: Response mapped to `ICD10CMCode` objects
6. **Complete**: `LookupResult` returned to user

### Error States

- **ValidationError**: Malformed input (invalid code format)
- **CodeNotFoundError**: Valid format but code doesn't exist
- **APITimeoutError**: Request took too long (>30s)
- **APIRateLimitError**: Too many requests (429 status)
- **APIError**: Other API failures (500-series, network errors)

## Validation Rules Summary

### ICD10CMCode
- Code format: `^[A-Z][0-9]{2}(\.[0-9]{1,4})?$`
- Description: Non-empty string, trimmed
- Example valid: "E11.9", "A15", "Z23"
- Example invalid: "123", "e11.9" (lowercase), "INVALID"

### LookupResult
- `codes` must be list (can be empty)
- `total_count` must be >= 0
- `match_type` must be one of: "exact", "partial", "none"
- `match_type` must match `codes` length:
  - "none" → len(codes) == 0
  - "exact" → len(codes) == 1
  - "partial" → len(codes) > 1

### Input Validation (in adapter)
- String input: Must not be empty, whitespace trimmed
- Pydantic model input: Must have `code` or `__str__()` method
- Limit parameter: Must be 1-500 (API constraint)

## Serialization Examples

### ICD10CMCode JSON
```json
{
  "code": "E11.9",
  "description": "Type 2 diabetes mellitus without complications",
  "is_partial": false
}
```

### LookupResult JSON
```json
{
  "query": "A15",
  "codes": [
    {
      "code": "A15.0",
      "description": "Tuberculosis of lung",
      "is_partial": true
    },
    {
      "code": "A15.4",
      "description": "Tuberculosis of intrathoracic lymph nodes",
      "is_partial": true
    }
  ],
  "total_count": 7,
  "match_type": "partial",
  "source": "clinical_tables"
}
```

## Performance Considerations

- Pydantic v2 uses Rust core for fast validation
- Models are immutable (frozen) for safety
- JSON serialization is optimized via Pydantic's C bindings
- No database models - all data is ephemeral (API responses)

## Future Extensibility

This data model supports future code sets by:
1. Adding new Pydantic models (e.g., `CPTCode`, `LOINCCode`)
2. Implementing `CodeSetAdapter` for new adapters
3. Reusing `LookupResult` with generic code types
4. Keeping models in separate files for easy discovery
