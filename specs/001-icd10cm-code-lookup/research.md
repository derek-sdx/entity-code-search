# Research: ICD-10-CM Code Lookup

**Feature**: 001-icd10cm-code-lookup  
**Date**: 2025-10-29  
**Purpose**: Technical research for implementation decisions

## HTTP Client Selection

**Decision**: Use `httpx` for HTTP requests

**Rationale**:
- Native async/await support (required for async library functions)
- Similar API to `requests` (familiar to Python developers)
- Excellent type hint support
- Built-in connection pooling and HTTP/2 support
- Well-maintained and widely adopted

**Alternatives Considered**:
- `requests`: Synchronous only, would block on I/O
- `aiohttp`: More complex API, requires session management
- `urllib3`: Too low-level for our needs

## Pydantic Version

**Decision**: Use Pydantic v2

**Rationale**:
- Modern Python type system integration
- Better performance than v1 (Rust core)
- FastAPI 0.100+ uses Pydantic v2 (compatibility)
- Improved validation error messages
- `Field` with better typing support

**Alternatives Considered**:
- Pydantic v1: Deprecated, slower
- dataclasses: No runtime validation, less feature-rich
- attrs: Less common in FastAPI ecosystem

## Adapter Pattern Implementation

**Decision**: Use `typing.Protocol` for `CodeSetAdapter` interface

**Rationale**:
- Structural subtyping (duck typing with type safety)
- No need for inheritance (lighter weight)
- Python 3.8+ standard library feature
- Better for extensibility (future adapters don't need to inherit)

**Example**:
```python
from typing import Protocol

class CodeSetAdapter(Protocol):
    async def lookup_code(self, code: str) -> LookupResult: ...
    async def search_codes(self, term: str, limit: int) -> list[LookupResult]: ...
```

**Alternatives Considered**:
- Abstract Base Class (ABC): Requires inheritance, more rigid
- Informal interface: No type checking

## Error Handling Strategy

**Decision**: Custom exception hierarchy with specific error types

**Rationale**:
- Users can catch specific errors (CodeNotFoundError vs APIError)
- Clear error messages per SC-007 (self-explanatory)
- Wraps underlying httpx/network errors with context

**Exception Hierarchy**:
```
EntityCodeSearchError (base)
├── CodeNotFoundError (invalid/unknown code)
├── APIError (upstream service failure)
│   ├── APITimeoutError
│   └── APIRateLimitError
└── ValidationError (malformed input)
```

**Alternatives Considered**:
- Return `None` on errors: Ambiguous, hard to debug
- Return `Result[T, E]` type: Not idiomatic Python
- Use existing exceptions: Less semantic meaning

## Retry Logic

**Decision**: Implement exponential backoff with `tenacity` library

**Rationale**:
- Handles transient network failures gracefully
- Configurable retry attempts and delays
- Respects API rate limits (if encountered)
- Standard pattern for HTTP clients

**Configuration**:
- Max 3 retry attempts
- Exponential backoff: 1s, 2s, 4s
- Retry on: 429 (rate limit), 500-series errors, network errors
- No retry on: 400-series (except 429), successful responses

**Alternatives Considered**:
- No retries: Poor reliability
- Manual retry loop: Reinventing the wheel
- urllib3 Retry: Less flexible than tenacity

## Clinical Tables API Integration

**Decision**: Direct REST API calls to `https://clinicaltables.nlm.nih.gov/api/icd10cm/v3/search`

**Rationale**:
- Official NLM (National Library of Medicine) service
- Free, no authentication required
- Well-documented response format
- Reliable uptime (government-maintained)

**API Response Format** (from tables_api_docs.hmtl):
```json
[
  71,                                    // Total result count
  ["A15.0", "A15.4", ...],              // Code array
  null,                                  // Extra fields (not used)
  [["A15.0", "Tuberculosis of lung"], ...] // Display strings
]
```

**Query Parameters**:
- `terms`: Search string (required)
- `sf`: Search fields (default: "code,name")
- `df`: Display fields (default: "code,name")
- `maxList` or `count`: Results limit (default: 7, max: 500)

**Alternatives Considered**:
- Local ICD-10-CM database: Adds storage complexity, needs updates
- Other APIs (e.g., CDC PHIN VADS): More complex authentication
- Web scraping: Unreliable, violates terms of service

## Testing Strategy

**Decision**: Three-tier test approach

###Contract Tests
- **Purpose**: Verify Clinical Tables API response format hasn't changed
- **Approach**: Make real API calls with known codes, assert structure
- **Tools**: pytest, httpx
- **Frequency**: Run in CI, can be slow

### Integration Tests
- **Purpose**: Verify end-to-end user journeys work
- **Approach**: Test all three user stories from spec (string, model, LLM)
- **Tools**: pytest, pytest-asyncio
- **Mocking**: Mock httpx responses for speed

### Unit Tests
- **Purpose**: Verify individual components
- **Approach**: Test adapters, models, exceptions in isolation
- **Tools**: pytest, unittest.mock
- **Coverage Goal**: >90% for core logic

**Test Coverage Areas** (per user's note):
- ✅ Valid code lookup (exact match)
- ✅ Partial code lookup (multiple results)
- ✅ Invalid code handling
- ✅ Malformed code handling
- ✅ API unavailability
- ✅ API timeout
- ✅ API rate limiting
- ✅ Empty result set
- ✅ Pydantic model input conversion
- ✅ Result limit parameter
- ✅ CLI commands

**Alternatives Considered**:
- Only integration tests: Slow, hard to isolate failures
- Only unit tests: Doesn't catch integration issues
- Manual testing: Not repeatable, no regression detection

## Async vs Sync API

**Decision**: Provide both async and sync interfaces

**Rationale**:
- Async for FastAPI/async frameworks (primary use case)
- Sync convenience wrapper for simple scripts/Jupyter notebooks
- Constitution principle III: seamless integration with Python tooling

**Implementation**:
```python
# Async (primary)
async def lookup_code_async(code: str) -> LookupResult: ...

# Sync (convenience wrapper)
def lookup_code(code: str) -> LookupResult:
    return asyncio.run(lookup_code_async(code))
```

**Alternatives Considered**:
- Async only: Forces async in all contexts (inconvenient for simple uses)
- Sync only: Blocks FastAPI/async applications
- Separate sync/async implementations: Code duplication

## Type Annotations Strategy

**Decision**: Use modern Python 3.13+ type hints throughout

**Features**:
- `from __future__ import annotations` for forward references (if needed)
- `typing.Protocol` for interfaces
- `typing.TypeVar` for generics
- `typing.Literal` for string constants
- Pydantic models for runtime validation
- `mypy --strict` in CI

**Example**:
```python
from typing import Protocol, TypeVar

T = TypeVar("T", bound="CodeSetAdapter")

class CodeSetAdapter(Protocol):
    async def lookup_code(self, code: str) -> LookupResult: ...
```

**Alternatives Considered**:
- Minimal type hints: Doesn't satisfy constitution requirement
- Type comments: Old style, less readable

## Summary of Key Decisions

| Decision Area | Choice | Rationale |
|---------------|--------|-----------|
| HTTP Client | httpx | Async support, type hints, familiar API |
| Data Validation | Pydantic v2 | FastAPI compatibility, performance, type safety |
| Interface Pattern | typing.Protocol | Structural subtyping, extensibility |
| Error Handling | Custom exception hierarchy | Specific error types, clear messages |
| Retry Logic | tenacity with exponential backoff | Handles transient failures gracefully |
| API Integration | Clinical Tables API (NLM) | Official, free, reliable, well-documented |
| Testing Strategy | Three-tier (contract/integration/unit) | Comprehensive coverage, fast feedback |
| Async Strategy | Both async and sync interfaces | Flexibility for different use cases |
| Type Annotations | Modern Python 3.13+ hints | Constitution compliance, safety |

## Open Questions

None - all technical decisions resolved.
