# Library API Contract

**Feature**: ICD-10-CM Code Lookup  
**Date**: 2025-10-29  
**Purpose**: Define the public library API surface

## Public API Overview

The library exposes a simple, typed Python API through `entity_code_search` package.

### Top-Level Imports

```python
from entity_code_search import (
    # Main functions
    lookup_code,              # Sync wrapper
    lookup_code_async,        # Async primary
    
    # Models
    ICD10CMCode,
    LookupResult,
    
    # Exceptions
    EntityCodeSearchError,
    CodeNotFoundError,
    APIError,
    APITimeoutError,
    APIRateLimitError,
    ValidationError,
)
```

---

## Core Functions

### `lookup_code_async`

Async function to look up ICD-10-CM codes.

**Signature**:
```python
async def lookup_code_async(
    code: str | ICD10CMCode,
    *,
    limit: int = 7,
    timeout: float = 30.0,
) -> LookupResult:
    ...
```

**Parameters**:
- `code`: The ICD-10-CM code to look up
  - Type: `str` (e.g., "E11.9") or `ICD10CMCode` Pydantic model
  - Whitespace is trimmed automatically
  - Case-insensitive (converted to uppercase)
- `limit`: Maximum number of results to return for partial matches
  - Type: `int`
  - Default: `7`
  - Range: `1-500` (API constraint)
- `timeout`: Request timeout in seconds
  - Type: `float`
  - Default: `30.0`

**Returns**:
- `LookupResult`: Object containing matched codes and metadata

**Raises**:
- `ValidationError`: If code format is invalid
- `CodeNotFoundError`: If code doesn't exist in ICD-10-CM
- `APITimeoutError`: If request exceeds timeout
- `APIRateLimitError`: If API rate limit exceeded
- `APIError`: For other API failures

**Examples**:
```python
# Exact match
result = await lookup_code_async("E11.9")
assert result.match_type == "exact"
assert len(result.codes) == 1
print(result.codes[0].description)
# "Type 2 diabetes mellitus without complications"

# Partial match
result = await lookup_code_async("A15")
assert result.match_type == "partial"
assert len(result.codes) > 1

# With Pydantic model
code_model = ICD10CMCode(code="E11.9", description="", is_partial=False)
result = await lookup_code_async(code_model)

# Custom limit
result = await lookup_code_async("A15", limit=20)
assert len(result.codes) <= 20
```

---

### `lookup_code`

Synchronous wrapper for `lookup_code_async`.

**Signature**:
```python
def lookup_code(
    code: str | ICD10CMCode,
    *,
    limit: int = 7,
    timeout: float = 30.0,
) -> LookupResult:
    ...
```

**Parameters**: Same as `lookup_code_async`

**Returns**: Same as `lookup_code_async`

**Raises**: Same as `lookup_code_async`

**Implementation Note**: Uses `asyncio.run()` internally

**Examples**:
```python
# Simple synchronous usage (no async/await needed)
result = lookup_code("E11.9")
print(result.codes[0].description)
```

---

## Data Models

### `ICD10CMCode`

Pydantic model representing a single ICD-10-CM code.

**Fields**:
```python
class ICD10CMCode(BaseModel):
    code: str                   # e.g., "E11.9"
    description: str            # e.g., "Type 2 diabetes..."
    is_partial: bool = False    # True if part of partial match
```

**Methods**:
- `__str__() -> str`: Returns formatted `"{code} - {description}"`
- `model_dump() -> dict`: Serialize to dictionary
- `model_dump_json() -> str`: Serialize to JSON

**Usage**:
```python
code = ICD10CMCode(
    code="E11.9",
    description="Type 2 diabetes mellitus without complications",
    is_partial=False
)
print(code)  # "E11.9 - Type 2 diabetes mellitus without complications"
print(code.model_dump_json())  # JSON string
```

---

### `LookupResult`

Pydantic model representing lookup operation outcome.

**Fields**:
```python
class LookupResult(BaseModel):
    query: str                                    # Original search query
    codes: list[ICD10CMCode]                      # Matched codes
    total_count: int                              # Total matches available
    match_type: Literal["exact", "partial", "none"]  # Match classification
    source: str = "clinical_tables"               # Data source
```

**Computed Properties**:
```python
@property
def has_results(self) -> bool:
    return len(self.codes) > 0

@property
def is_exact_match(self) -> bool:
    return self.match_type == "exact"
```

**Methods**:
- `first() -> ICD10CMCode | None`: Returns first code or None
- `model_dump() -> dict`: Serialize to dictionary
- `model_dump_json() -> str`: Serialize to JSON

**Usage**:
```python
result = lookup_code("E11.9")

if result.has_results:
    first_code = result.first()
    print(f"Found: {first_code}")
    
if result.is_exact_match:
    print("Exact match!")
    
# Iterate all codes
for code in result.codes:
    print(f"{code.code}: {code.description}")
```

---

## Exceptions

### `EntityCodeSearchError`

Base exception for all library errors.

```python
class EntityCodeSearchError(Exception):
    """Base exception for entity_code_search library"""
    pass
```

---

### `CodeNotFoundError`

Raised when a code doesn't exist or is invalid.

```python
class CodeNotFoundError(EntityCodeSearchError):
    def __init__(self, code: str, message: str | None = None):
        self.code = code
        self.message = message or f"Code '{code}' not found"
        super().__init__(self.message)
```

**Usage**:
```python
try:
    result = lookup_code("INVALID")
except CodeNotFoundError as e:
    print(f"Code not found: {e.code}")
    print(e.message)
```

---

### `APIError`

Raised for upstream API failures.

```python
class APIError(EntityCodeSearchError):
    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        source: str = "clinical_tables"
    ):
        self.message = message
        self.status_code = status_code
        self.source = source
        super().__init__(message)
```

**Subclasses**:
- `APITimeoutError(APIError)`: Request timeout
- `APIRateLimitError(APIError)`: Rate limit exceeded (429)

**Usage**:
```python
try:
    result = lookup_code("E11.9")
except APITimeoutError:
    print("Request timed out, please retry")
except APIRateLimitError:
    print("Rate limit exceeded, wait before retrying")
except APIError as e:
    print(f"API error: {e.message} (status: {e.status_code})")
```

---

### `ValidationError`

Raised for input validation failures.

```python
class ValidationError(EntityCodeSearchError):
    def __init__(self, field: str, value: Any, message: str):
        self.field = field
        self.value = value
        self.message = message
        super().__init__(message)
```

**Usage**:
```python
try:
    result = lookup_code("")  # Empty string
except ValidationError as e:
    print(f"Invalid {e.field}: {e.message}")
```

---

## Type Annotations

All public functions and classes are fully typed with Python 3.13+ type hints.

**Example with type checker**:
```python
from entity_code_search import lookup_code, LookupResult, ICD10CMCode

# Type checker knows the return type
result: LookupResult = lookup_code("E11.9")

# Type checker knows first() can return None
first_code: ICD10CMCode | None = result.first()

if first_code is not None:
    # Type narrowing: first_code is ICD10CMCode here
    description: str = first_code.description
```

---

## FastAPI Integration Example

The library is designed for seamless FastAPI integration:

```python
from fastapi import FastAPI, HTTPException
from entity_code_search import lookup_code_async, LookupResult, CodeNotFoundError

app = FastAPI()

@app.get("/codes/{code}", response_model=LookupResult)
async def get_code(code: str, limit: int = 7):
    """Look up an ICD-10-CM code"""
    try:
        return await lookup_code_async(code, limit=limit)
    except CodeNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

**Response automatically serialized via Pydantic**:
```json
{
  "query": "E11.9",
  "codes": [
    {
      "code": "E11.9",
      "description": "Type 2 diabetes mellitus without complications",
      "is_partial": false
    }
  ],
  "total_count": 1,
  "match_type": "exact",
  "source": "clinical_tables"
}
```

---

## Django Integration Example

```python
from django.http import JsonResponse
from entity_code_search import lookup_code, CodeNotFoundError

def lookup_icd10(request, code):
    """Django view for ICD-10-CM lookup"""
    try:
        result = lookup_code(code)  # Sync version for Django
        return JsonResponse(result.model_dump())
    except CodeNotFoundError as e:
        return JsonResponse({"error": e.message}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
```

---

## Contract Test Requirements

Tests must verify:

1. **Function Signatures**: All public functions exist with correct signatures
2. **Return Types**: Functions return documented types
3. **Exception Handling**: All documented exceptions are raised appropriately
4. **Pydantic Models**: Models serialize/deserialize correctly
5. **Type Annotations**: All public APIs have type hints
6. **Import Structure**: Top-level imports work as documented

**Example Contract Test**:
```python
import pytest
from entity_code_search import lookup_code, ICD10CMCode, LookupResult

def test_public_api_contract():
    """Verify public API contract"""
    # Function exists and is callable
    assert callable(lookup_code)
    
    # Returns correct type
    result = lookup_code("E11.9")
    assert isinstance(result, LookupResult)
    
    # Models are exportable
    assert ICD10CMCode is not None
    
    # Models have expected fields
    code = result.first()
    assert hasattr(code, 'code')
    assert hasattr(code, 'description')
    assert hasattr(code, 'is_partial')
```

---

## Stability Guarantees

- **Semantic Versioning**: Breaking changes only in major versions
- **Deprecation Policy**: Deprecated APIs remain for at least one minor version
- **Type Safety**: All public APIs maintain type annotations
- **Backward Compatibility**: New optional parameters added without breaking existing calls

---

## Not Part of Public API

These are implementation details and may change:

- `ClinicalTablesClient` (internal HTTP client)
- `ClinicalTablesResponse` (internal parsing model)
- `ICD10CMAdapter` (internal adapter implementation)
- Any module in `core/` or `adapters/` not explicitly exported
- CLI implementation details (only CLI commands are stable)
