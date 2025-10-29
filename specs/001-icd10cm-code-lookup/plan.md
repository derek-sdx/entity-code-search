# Implementation Plan: ICD-10-CM Code Lookup

**Branch**: `001-icd10cm-code-lookup` | **Date**: 2025-10-29 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-icd10cm-code-lookup/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implement a library-first ICD-10-CM code lookup system that accepts string or Pydantic model inputs and retrieves official code descriptions from the Clinical Tables API. The system will support both exact and partial code matches, handle errors gracefully, and integrate seamlessly with Python backend frameworks.

## Technical Context

**Language/Version**: Python 3.13+ (per constitution)  
**Primary Dependencies**: 
- `uv` (package manager, per constitution)
- `httpx` (async HTTP client for API calls)
- `pydantic` v2 (data validation and models)
- `typer` (CLI framework, per constitution)
- `pytest` (testing framework, per constitution)
- `pytest-asyncio` (async test support)
- `ruff` (linting/formatting, per constitution)

**Storage**: N/A (stateless API client)  
**Testing**: pytest with unit, integration, and contract tests (per constitution)  
**Target Platform**: Cross-platform Python (Linux, macOS, Windows)  
**Project Type**: Library-first with CLI wrapper (per constitution)  
**Performance Goals**: 
- API response time <2 seconds (SC-001)
- Support concurrent requests (async/await)
- 95% success rate for valid lookups (SC-006)

**Constraints**: 
- Clinical Tables API rate limits (unknown, will implement retry with exponential backoff)
- API pagination limit: 500 results per request, 7500 total retrievable
- Network dependency (requires internet connectivity)

**Scale/Scope**: 
- Single feature: ICD-10-CM lookup only (other code sets deferred)
- ~70,000 ICD-10-CM codes available via API
- Expected usage: dozens to hundreds of lookups per session

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Verify alignment with `.specify/memory/constitution.md`:

- [x] **Conceptual Simplicity**: Is this feature truly necessary? Does it simplify user workflows?
  - ✅ PASS: Core lookup functionality is essential for the project's stated purpose. Single responsibility: look up ICD-10-CM codes and return descriptions. No unnecessary abstractions.
  
- [x] **Library-First**: Can core logic be implemented independent of CLI concerns?
  - ✅ PASS: Lookup logic will live in `src/entity_code_search/core/` and `adapters/`. CLI in `cli/` will be a thin wrapper calling library functions. Library can be imported and used directly in FastAPI/Django without CLI.
  
- [x] **Python Tooling Integration**: Does the design work seamlessly with FastAPI/Django/Flask patterns?
  - ✅ PASS: Using `httpx` for async support, Pydantic for data models (FastAPI-compatible), and returning structured objects. Can be used as: `from entity_code_search import lookup_code`.
  
- [x] **Extensible Codebase Design**: If adding new codebase support, is the interface clear and minimal?
  - ✅ PASS: Implementing adapter pattern. `ICD10CMAdapter` implements `CodeSetAdapter` protocol. Future code sets (CPT, LOINC) can implement same protocol with minimal changes to core.
  
- [x] **Type Annotations**: All public functions/classes will be annotated (Python 3.13+)
  - ✅ PASS: All functions will use modern type hints. Pydantic models provide runtime validation. Will use `typing` module features (e.g., `Protocol`, `TypeVar`).
  
- [x] **Testing Strategy**: Library functions have unit tests; critical journeys have integration tests
  - ✅ PASS: Unit tests for adapters, models, error handling. Integration tests for end-to-end lookups against real API. Contract tests for API response parsing.

**Gate Status**: ✅ ALL GATES PASSED - Proceeding to Phase 0

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
src/entity_code_search/
├── __init__.py                    # Public library API exports
├── core/
│   ├── __init__.py
│   ├── lookup.py                  # Main lookup orchestration logic
│   └── exceptions.py              # Custom exceptions (CodeNotFoundError, APIError, etc.)
├── adapters/
│   ├── __init__.py
│   ├── base.py                    # CodeSetAdapter Protocol definition
│   ├── icd10cm.py                 # ICD10CMAdapter implementation
│   └── clinical_tables_client.py  # HTTP client for Clinical Tables API
├── models/
│   ├── __init__.py
│   ├── code.py                    # ICD10CMCode Pydantic model
│   └── result.py                  # LookupResult Pydantic model
└── cli/
    ├── __init__.py
    └── main.py                    # Typer CLI application

tests/
├── contract/
│   ├── __init__.py
│   └── test_clinical_tables_api.py  # Verify API response format
├── integration/
│   ├── __init__.py
│   ├── test_code_lookup.py          # End-to-end string lookup
│   ├── test_model_lookup.py         # End-to-end model lookup
│   └── test_cli.py                  # CLI integration tests
└── unit/
    ├── __init__.py
    ├── adapters/
    │   ├── test_icd10cm_adapter.py
    │   └── test_clinical_tables_client.py
    ├── core/
    │   ├── test_lookup.py
    │   └── test_exceptions.py
    └── models/
        ├── test_code.py
        └── test_result.py

pyproject.toml                     # uv project configuration
README.md                          # Project documentation
.ruff.toml                         # Ruff configuration
```

**Structure Decision**: Using library-first structure per constitution. Core lookup logic in `core/`, adapter pattern in `adapters/` for extensibility, Pydantic models in `models/`, and thin CLI wrapper in `cli/`. Three-tier test structure: contract tests verify API format, integration tests verify user journeys, unit tests verify component logic.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**Status**: ✅ NO VIOLATIONS - No complexity tracking needed

The design adheres to all constitution principles without requiring additional complexity.

---

## Post-Design Constitution Re-Check

*Re-evaluation after Phase 1 design completion*

- [x] **Conceptual Simplicity**: Design maintains single responsibility
  - ✅ PASS: Clear separation: models, adapters, core logic. No over-engineering.
  - Data flow is linear: input → adapter → API → parsing → output
  
- [x] **Library-First**: Design keeps CLI separate from core logic
  - ✅ PASS: `/core` and `/adapters` have zero CLI dependencies
  - CLI in `/cli` imports from `/core`, never vice versa
  - Library functions testable without CLI instantiation
  
- [x] **Python Tooling Integration**: Design integrates well with frameworks
  - ✅ PASS: Async functions work with FastAPI naturally
  - Pydantic models serialize to JSON automatically
  - Can be imported as: `from entity_code_search import lookup_code`
  
- [x] **Extensible Codebase Design**: Adapter pattern supports future code sets
  - ✅ PASS: `CodeSetAdapter` Protocol is clean interface
  - Adding CPT/LOINC adapters won't require changes to core logic
  - Each adapter is self-contained in its own file
  
- [x] **Type Annotations**: All artifacts show full type annotation strategy
  - ✅ PASS: research.md documents type annotation approach
  - data-model.md shows Pydantic models with typed fields
  - library_api.md shows all function signatures with types
  
- [x] **Testing Strategy**: Three-tier testing approach defined
  - ✅ PASS: Contract/integration/unit tests clearly separated
  - quickstart.md provides validation tests for each user story
  - >90% coverage target set

**Final Gate Status**: ✅ ALL GATES PASSED - Ready for implementation
