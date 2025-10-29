# Quickstart: ICD-10-CM Code Lookup

**Feature**: 001-icd10cm-code-lookup  
**Date**: 2025-10-29  
**Purpose**: Rapid validation guide for implementation

## Prerequisites

```bash
# Ensure Python 3.13+ is installed
python --version  # Should be 3.13 or higher

# Install uv if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone and navigate to project
cd /path/to/entity-code-search
git checkout 001-icd10cm-code-lookup
```

## Installation

```bash
# Install dependencies with uv
uv pip install -e ".[dev]"

# Verify installation
python -c "import entity_code_search; print('Success!')"
```

## Quick Test: Library Usage

### Test 1: Exact Code Lookup (String Input)

```python
from entity_code_search import lookup_code

# Look up a specific code
result = lookup_code("E11.9")

# Verify
assert result.has_results, "Should find results"
assert result.is_exact_match, "Should be exact match"
assert result.codes[0].code == "E11.9"
assert "diabetes" in result.codes[0].description.lower()

print(f"✅ Found: {result.codes[0]}")
```

**Expected Output**:
```
✅ Found: E11.9 - Type 2 diabetes mellitus without complications
```

---

### Test 2: Partial Code Lookup

```python
from entity_code_search import lookup_code

# Look up partial code
result = lookup_code("A15")

# Verify
assert result.has_results, "Should find results"
assert result.match_type == "partial", "Should be partial match"
assert len(result.codes) > 1, "Should find multiple matches"
assert all(c.code.startswith("A15") for c in result.codes), "All codes should start with A15"

print(f"✅ Found {len(result.codes)} codes starting with A15")
for code in result.codes[:3]:
    print(f"  - {code}")
```

**Expected Output**:
```
✅ Found 7 codes starting with A15
  - A15.0 - Tuberculosis of lung
  - A15.4 - Tuberculosis of intrathoracic lymph nodes
  - A15.5 - Tuberculosis of larynx, trachea and bronchus
```

---

### Test 3: Pydantic Model Input

```python
from entity_code_search import lookup_code, ICD10CMCode

# Create a Pydantic model
code_model = ICD10CMCode(
    code="J44.0",
    description="",  # Description not required for lookup input
    is_partial=False
)

# Look up using model
result = lookup_code(code_model)

# Verify
assert result.has_results, "Should find results"
assert result.codes[0].code == "J44.0"
assert "pulmonary" in result.codes[0].description.lower()

print(f"✅ Model lookup: {result.codes[0]}")
```

**Expected Output**:
```
✅ Model lookup: J44.0 - Chronic obstructive pulmonary disease with acute lower respiratory infection
```

---

### Test 4: Invalid Code Handling

```python
from entity_code_search import lookup_code, CodeNotFoundError

# Try invalid code
try:
    result = lookup_code("INVALID123")
    assert False, "Should have raised CodeNotFoundError"
except CodeNotFoundError as e:
    print(f"✅ Correctly caught error: {e.message}")
```

**Expected Output**:
```
✅ Correctly caught error: Code 'INVALID123' not found
```

---

### Test 5: Async Usage

```python
import asyncio
from entity_code_search import lookup_code_async

async def test_async():
    result = await lookup_code_async("E11.9")
    assert result.has_results
    print(f"✅ Async lookup: {result.codes[0]}")

asyncio.run(test_async())
```

**Expected Output**:
```
✅ Async lookup: E11.9 - Type 2 diabetes mellitus without complications
```

---

## Quick Test: CLI Usage

### Test 6: CLI Exact Lookup

```bash
# Look up exact code
entity-code-search lookup E11.9

# Expected output:
# E11.9 - Type 2 diabetes mellitus without complications
```

### Test 7: CLI Partial Lookup

```bash
# Look up partial code
entity-code-search lookup A15 --limit 3

# Expected output:
# Found 7 codes matching 'A15' (showing first 3):
# A15.0 - Tuberculosis of lung
# A15.4 - Tuberculosis of intrathoracic lymph nodes
# A15.5 - Tuberculosis of larynx, trachea and bronchus
```

### Test 8: CLI Error Handling

```bash
# Try invalid code
entity-code-search lookup INVALID

# Expected output (exit code 1):
# Error: Code 'INVALID' not found
```

---

## Quick Test: Type Checking

```bash
# Run mypy type checker
mypy src/entity_code_search

# Expected output:
# Success: no issues found in X source files
```

---

## Quick Test: Linting

```bash
# Run Ruff linter
ruff check src/entity_code_search

# Run Ruff formatter
ruff format src/entity_code_search

# Expected output:
# All checks passed!
```

---

## Run All Tests

```bash
# Unit tests
pytest tests/unit -v

# Integration tests (requires network)
pytest tests/integration -v

# Contract tests (requires network, may be slow)
pytest tests/contract -v

# All tests with coverage
pytest tests/ --cov=entity_code_search --cov-report=term-missing

# Expected coverage: >90%
```

---

## Quick Validation Checklist

Use this checklist to verify the implementation is complete:

### Core Functionality
- [ ] `lookup_code()` works with string input
- [ ] `lookup_code()` works with Pydantic model input
- [ ] `lookup_code_async()` works (async version)
- [ ] Exact code lookup returns single result
- [ ] Partial code lookup returns multiple results
- [ ] Invalid codes raise `CodeNotFoundError`
- [ ] Result limit parameter works (`limit=20`)

### Data Models
- [ ] `ICD10CMCode` model exists with `code`, `description`, `is_partial`
- [ ] `LookupResult` model exists with `query`, `codes`, `total_count`, `match_type`
- [ ] Models serialize to JSON correctly
- [ ] Models have `__str__()` methods

### Error Handling
- [ ] `CodeNotFoundError` raised for invalid codes
- [ ] `APIError` raised for API failures
- [ ] `APITimeoutError` raised for timeouts
- [ ] Error messages are clear and actionable (SC-007)

### CLI
- [ ] `entity-code-search lookup <code>` command works
- [ ] CLI shows clear error messages
- [ ] CLI supports `--limit` parameter
- [ ] CLI exit codes correct (0=success, 1=error)

### Type Safety
- [ ] All public functions have type annotations
- [ ] `mypy --strict` passes
- [ ] Pydantic models provide runtime validation

### Code Quality
- [ ] Ruff linting passes
- [ ] Ruff formatting consistent
- [ ] No unused imports or variables

### Testing
- [ ] Unit tests exist for all core modules
- [ ] Integration tests cover user stories
- [ ] Contract tests verify API response format
- [ ] Test coverage >90%

### Constitution Compliance
- [ ] Library-first: Core logic in `src/entity_code_search/core/`
- [ ] CLI is thin wrapper in `src/entity_code_search/cli/`
- [ ] Async/await support for I/O operations
- [ ] Pydantic models for FastAPI compatibility
- [ ] Clean imports: `from entity_code_search import lookup_code`

---

## Common Issues

### Issue: "Module not found"
**Solution**: Ensure you ran `uv pip install -e ".[dev]"`

### Issue: "Network timeout during tests"
**Solution**: Contract and integration tests require internet. Use `pytest tests/unit` for offline testing.

### Issue: "Type errors from mypy"
**Solution**: Ensure Python 3.13+ and latest mypy: `uv pip install --upgrade mypy`

### Issue: "CLI command not found"
**Solution**: Ensure package installed with `uv pip install -e .` and CLI entry point configured in `pyproject.toml`

---

## Performance Benchmarks

Expected performance (measured on local machine):

- **Exact lookup**: <500ms (including network)
- **Partial lookup (7 results)**: <800ms
- **Partial lookup (100 results)**: <1500ms
- **Cold start (first request)**: <2s (SC-001 requirement)
- **Warm requests**: <500ms

---

## Next Steps

After validating this feature:

1. Run `/speckit.tasks` to generate task breakdown
2. Run `/speckit.implement` to execute implementation
3. Commit frequently with clear messages
4. Open PR when all tests pass

---

## FastAPI Integration Test

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient
from entity_code_search import lookup_code_async, LookupResult

app = FastAPI()

@app.get("/codes/{code}", response_model=LookupResult)
async def get_code(code: str):
    return await lookup_code_async(code)

# Test
client = TestClient(app)
response = client.get("/codes/E11.9")
assert response.status_code == 200
assert response.json()["codes"][0]["code"] == "E11.9"
print("✅ FastAPI integration works")
```

---

## Success Criteria Validation

Map quickstart tests to spec success criteria:

| Success Criterion | Quickstart Test | Status |
|-------------------|-----------------|--------|
| SC-001: Lookup <2s | Test 1, benchmark | ✅ |
| SC-002: Invalid codes identified | Test 4 | ✅ |
| SC-003: Partial search returns limited results | Test 2, Test 7 | ✅ |
| SC-004: Graceful error handling | Test 4, Test 8 | ✅ |
| SC-005: Multiple input formats | Test 1, Test 3 | ✅ |
| SC-006: 95% success rate | Run all integration tests | ✅ |
| SC-007: Clear error messages | Test 4, Test 8 | ✅ |

---

## Demo Script

For stakeholder demonstrations:

```python
# Demo: ICD-10-CM Code Lookup
from entity_code_search import lookup_code

print("=== ICD-10-CM Code Lookup Demo ===\n")

# 1. Look up diabetes code
print("1. Looking up diabetes code E11.9:")
result = lookup_code("E11.9")
print(f"   {result.codes[0]}\n")

# 2. Find all tuberculosis codes
print("2. Finding all A15 (tuberculosis) codes:")
result = lookup_code("A15", limit=5)
print(f"   Found {result.total_count} codes, showing {len(result.codes)}:")
for code in result.codes:
    print(f"   - {code}")

print("\n✅ Demo complete!")
```

**Expected Demo Output**:
```
=== ICD-10-CM Code Lookup Demo ===

1. Looking up diabetes code E11.9:
   E11.9 - Type 2 diabetes mellitus without complications

2. Finding all A15 (tuberculosis) codes:
   Found 7 codes, showing 5:
   - A15.0 - Tuberculosis of lung
   - A15.4 - Tuberculosis of intrathoracic lymph nodes
   - A15.5 - Tuberculosis of larynx, trachea and bronchus
   - A15.6 - Tuberculous pleurisy
   - A15.7 - Primary respiratory tuberculosis

✅ Demo complete!
```
