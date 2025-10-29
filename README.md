# Entity Code Search

A Python library and CLI for looking up medical coding standards with support for forward and reverse search operations.

## Overview

Entity Code Search provides a simple, extensible API for working with medical code sets like ICD-10-CM. It's designed to help backend developers testing with PHI and language models that need to synthesize medical data.

### Core Operations

1. **Code Lookup**: Given a code string (e.g., `"E11.9"`), retrieve its official definition and metadata
2. **Reverse Code Lookup**: Given a description (e.g., `"Type 2 diabetes"`), fuzzy match against code definitions to find relevant codes

### Current Support

- **ICD-10-CM** (International Classification of Diseases, 10th Revision, Clinical Modification)

### Design Philosophy

Entity Code Search follows a **library-first architecture**:
- Core logic lives in importable Python modules
- Thin CLI wrapper using Typer for command-line usage
- Designed for seamless integration with FastAPI, Django, Flask, and other Python web frameworks
- Async-first for I/O-bound operations

See [`.specify/memory/constitution.md`](.specify/memory/constitution.md) for our core principles.

## Installation

```bash
# Using uv (recommended)
uv pip install entity-code-search

# Using pip
pip install entity-code-search
```

## Quick Start

### As a Library

```python
from entity_code_search import CodeLookup

# Initialize with ICD-10-CM
lookup = CodeLookup(codeset="icd10cm")

# Forward lookup: code → definition
result = lookup.search_code("E11.9")
print(result.description)  # "Type 2 diabetes mellitus without complications"

# Reverse lookup: description → codes
results = lookup.search_description("type 2 diabetes")
for match in results:
    print(f"{match.code}: {match.description} (score: {match.score})")
```

### As a CLI

```bash
# Forward lookup
entity-code-search lookup E11.9

# Reverse lookup
entity-code-search search "type 2 diabetes"

# Specify codeset explicitly
entity-code-search lookup E11.9 --codeset icd10cm
```

## Use Cases

### 1. Backend Testing with PHI
Generate realistic test data by searching for appropriate diagnosis codes:

```python
# Get a valid code for testing
code = lookup.search_description("hypertension")[0]
test_patient = {
    "diagnosis_code": code.code,
    "diagnosis_description": code.description
}
```

### 2. LLM Data Synthesis
Language models can call the API to ensure generated medical data uses valid codes:

```python
# LLM generates: "Patient has chronic kidney disease"
# Use reverse lookup to find the right code
matches = lookup.search_description("chronic kidney disease")
structured_output = {
    "condition": "chronic kidney disease",
    "icd10_code": matches[0].code
}
```

### 3. FastAPI Integration

```python
from fastapi import FastAPI
from entity_code_search import CodeLookup

app = FastAPI()
lookup = CodeLookup(codeset="icd10cm")

@app.get("/codes/{code}")
async def get_code(code: str):
    return await lookup.search_code_async(code)

@app.get("/search")
async def search_codes(q: str, limit: int = 10):
    return await lookup.search_description_async(q, limit=limit)
```

## Extending to New Code Sets

Entity Code Search is designed for easy extensibility. To add a new code set:

1. Implement the `CodeSetAdapter` protocol
2. Register your adapter with the lookup system
3. Use it like any other code set

```python
from entity_code_search.adapters import CodeSetAdapter

class MyCodeSetAdapter(CodeSetAdapter):
    def search_code(self, code: str) -> CodeResult:
        # Implement lookup logic
        pass
    
    def search_description(self, description: str) -> list[CodeResult]:
        # Implement fuzzy search logic
        pass

# Register and use
lookup = CodeLookup.register("my-codeset", MyCodeSetAdapter())
```

See [documentation](docs/) for detailed adapter implementation guide.

## Requirements

- Python 3.13+
- Type annotations required (enforced by Ruff)
- Dependencies managed via `uv`

## Development

```bash
# Clone the repository
git clone https://github.com/smarterdx/entity-code-search.git
cd entity-code-search

# Install with uv
uv pip install -e ".[dev]"

# Run tests
pytest

# Format and lint
ruff format .
ruff check .
```

## Project Structure

```
src/entity_code_search/
├── __init__.py       # Public library API
├── core/             # Core business logic
├── adapters/         # Code set adapters (ICD-10-CM, etc.)
├── models/           # Data models
└── cli/              # Thin CLI wrapper (Typer)

tests/
├── contract/         # API contract tests
├── integration/      # End-to-end tests
└── unit/             # Library function tests
```

## Contributing

Contributors with `@smarterdx.com` email addresses may contribute. All contributions require:
- Type annotations on new functions/classes
- Tests for new library functionality
- Updated documentation if public API changes

See [`.specify/memory/constitution.md`](.specify/memory/constitution.md) for development principles.

## License

[Add your license here]

## Support

For issues and questions:
- GitHub Issues: [Add repository URL]
- Internal: [Add internal contact info]
