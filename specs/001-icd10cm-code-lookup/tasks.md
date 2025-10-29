# Tasks: ICD-10-CM Code Lookup

**Feature Branch**: `001-icd10cm-code-lookup`  
**Input**: Design documents from `/specs/001-icd10cm-code-lookup/`  
**Prerequisites**: plan.md, spec.md, data-model.md, contracts/library_api.md, research.md, quickstart.md

**Tests Note**: This feature does not explicitly request test-driven development. Tests can be added in the Polish phase if needed for validation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `- [ ] [ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create src/entity_code_search/ directory structure with __init__.py files
- [ ] T002 Initialize Python project with uv and configure pyproject.toml (Python 3.13+, httpx, pydantic, typer, pytest dependencies)
- [ ] T003 [P] Configure ruff linting and formatting in .ruff.toml per constitution
- [ ] T004 [P] Create tests/ directory structure with unit/, integration/, and contract/ subdirectories

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T005 Create exception hierarchy in src/entity_code_search/core/exceptions.py (EntityCodeSearchError, CodeNotFoundError, APIError, APITimeoutError, APIRateLimitError, ValidationError)
- [ ] T006 [P] Create ICD10CMCode Pydantic model in src/entity_code_search/models/code.py with validation rules
- [ ] T007 [P] Create LookupResult Pydantic model in src/entity_code_search/models/result.py with computed properties
- [ ] T008 [P] Create ClinicalTablesResponse parsing model in src/entity_code_search/adapters/clinical_tables_client.py
- [ ] T009 Create CodeSetAdapter Protocol in src/entity_code_search/adapters/base.py defining lookup_code and validate_code methods
- [ ] T010 Implement ClinicalTablesClient HTTP client in src/entity_code_search/adapters/clinical_tables_client.py with httpx, retry logic, and timeout handling
- [ ] T011 Implement ICD10CMAdapter in src/entity_code_search/adapters/icd10cm.py implementing CodeSetAdapter Protocol

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Backend Developer Tests with Valid Code String (Priority: P1) 🎯 MVP

**Goal**: Enable backend developers to look up ICD-10-CM codes using plain strings and retrieve official descriptions

**Independent Test**: Provide known code string "E11.9" and verify returned description matches "Type 2 diabetes mellitus without complications". Test partial code "A15" and verify multiple tuberculosis codes are returned.

### Implementation for User Story 1

- [ ] T012 [US1] Implement core lookup_code_async() function in src/entity_code_search/core/lookup.py accepting string input, calling ICD10CMAdapter, handling errors, and returning LookupResult
- [ ] T013 [US1] Implement sync lookup_code() wrapper in src/entity_code_search/core/lookup.py using asyncio.run()
- [ ] T014 [US1] Add input validation for string codes in src/entity_code_search/core/lookup.py (format checking, whitespace trimming, uppercase conversion)
- [ ] T015 [US1] Implement exact match logic in ICD10CMAdapter returning single result for codes like "E11.9"
- [ ] T016 [US1] Implement partial match logic in ICD10CMAdapter returning multiple results for codes like "A15"
- [ ] T017 [US1] Add limit parameter support (1-500 range) in lookup functions and adapter
- [ ] T018 [US1] Configure public API exports in src/entity_code_search/__init__.py (lookup_code, lookup_code_async, ICD10CMCode, LookupResult, exceptions)

**Checkpoint**: At this point, User Story 1 should be fully functional - string lookup with exact and partial matches works

---

## Phase 4: User Story 2 - Developer Uses Structured Data Object (Priority: P2)

**Goal**: Enable developers to pass ICD10CMCode Pydantic models directly to lookup functions without manual string extraction

**Independent Test**: Create ICD10CMCode object with code "A15.0", pass to lookup_code(), verify correct description returned

### Implementation for User Story 2

- [ ] T019 [US2] Add ICD10CMCode model input support to lookup_code_async() in src/entity_code_search/core/lookup.py with __str__() or .code extraction
- [ ] T020 [US2] Add ICD10CMCode model input support to lookup_code() wrapper in src/entity_code_search/core/lookup.py
- [ ] T021 [US2] Add type hints for union type (str | ICD10CMCode) in both lookup functions
- [ ] T022 [US2] Update input validation to handle both string and model inputs in src/entity_code_search/core/lookup.py

**Checkpoint**: At this point, User Stories 1 AND 2 should both work - string input and Pydantic model input both supported

---

## Phase 5: User Story 3 - LLM Synthesizes Medical Data with Validation (Priority: P2)

**Goal**: Enable LLMs and AI systems to validate generated diagnosis codes and retrieve descriptions for accuracy checking

**Independent Test**: Simulate LLM generating code "J44.0", call lookup to validate, verify description "Chronic obstructive pulmonary disease with acute lower respiratory infection" is returned

### Implementation for User Story 3

- [ ] T023 [US3] Ensure lookup_code() handles validation use case by returning clear CodeNotFoundError for invalid codes in src/entity_code_search/core/lookup.py
- [ ] T024 [US3] Add validate_code() convenience function in src/entity_code_search/core/lookup.py returning bool without full lookup
- [ ] T025 [US3] Optimize partial match search for keyword queries (e.g., "diabetes") in ICD10CMAdapter by passing to API search terms parameter
- [ ] T026 [US3] Export validate_code() function in src/entity_code_search/__init__.py
- [ ] T027 [US3] Document LLM integration patterns in library API docstrings

**Checkpoint**: All user stories should now be independently functional - validation and search capabilities enabled

---

## Phase 6: CLI Wrapper (Per Constitution - Library-First)

**Purpose**: Thin CLI wrapper for command-line usage (library already works independently)

- [ ] T028 [P] Create Typer CLI application in src/entity_code_search/cli/main.py
- [ ] T029 [P] Implement "lookup" command in src/entity_code_search/cli/main.py calling lookup_code() and formatting output
- [ ] T030 [P] Add --limit parameter support to CLI lookup command
- [ ] T031 [P] Add error handling and user-friendly error messages in CLI
- [ ] T032 Configure CLI entry point in pyproject.toml as "entity-code-search" command

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T033 [P] Add comprehensive docstrings to all public functions in src/entity_code_search/ following library_api.md contracts
- [ ] T034 [P] Add type hints validation with mypy --strict configuration
- [ ] T035 [P] Update README.md with installation instructions, quickstart examples, and API documentation
- [ ] T036 Run ruff check and ruff format on entire codebase
- [ ] T037 Verify all constitution principles (library-first, type annotations, extensibility) are satisfied
- [ ] T038 Run quickstart.md validation scenarios manually to ensure all examples work
- [ ] T039 [P] Add logging statements for debugging using Python logging module
- [ ] T040 Verify error messages meet SC-007 (clear and actionable without technical support)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - User stories can proceed in parallel (if multiple developers)
  - Or sequentially in priority order: US1 (P1) → US2 (P2) → US3 (P2)
- **CLI (Phase 6)**: Depends on US1 completion minimum (can proceed once core lookup works)
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - No dependencies on US1 (independent)
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - No dependencies on US1/US2 (independent)

**Note**: While user stories can technically run in parallel, US1 provides the most fundamental value and is recommended as MVP scope.

### Within Each User Story

- **Phase 3 (US1)**: T012-T013 must complete before T014-T018 (core functions before enhancements)
- **Phase 4 (US2)**: T019-T020 depend on T012-T013 being complete (extends core functions)
- **Phase 5 (US3)**: T023-T024 depend on T012-T013 being complete (uses core functions)

### Parallel Opportunities

Within Phase 1 (Setup):
- T003 and T004 can run in parallel with T002

Within Phase 2 (Foundational):
- T006, T007, T008 (all models) can run in parallel
- T009 must complete before T010 and T011 (Protocol definition before implementation)
- T010 and T011 can run in parallel

Within Phase 6 (CLI):
- T028, T029, T030, T031 can all run in parallel (different command implementations)

Within Phase 7 (Polish):
- T033, T034, T035, T039 can all run in parallel (different files)

---

## Parallel Example: Foundational Phase

```bash
# After T001-T004 complete, launch in parallel:
Task: "Create ICD10CMCode Pydantic model in src/entity_code_search/models/code.py"
Task: "Create LookupResult Pydantic model in src/entity_code_search/models/result.py"
Task: "Create ClinicalTablesResponse parsing model in src/entity_code_search/adapters/clinical_tables_client.py"

# Then create Protocol:
Task: "Create CodeSetAdapter Protocol in src/entity_code_search/adapters/base.py"

# Then launch in parallel:
Task: "Implement ClinicalTablesClient HTTP client"
Task: "Implement ICD10CMAdapter"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only - Recommended)

1. Complete Phase 1: Setup (T001-T004)
2. Complete Phase 2: Foundational (T005-T011) - CRITICAL
3. Complete Phase 3: User Story 1 (T012-T018)
4. **STOP and VALIDATE**: Test US1 independently using quickstart.md scenarios
5. Optionally add CLI (Phase 6) for command-line demos
6. Deploy/demo MVP

**MVP Deliverable**: Backend developers can look up ICD-10-CM codes using strings, get exact or partial matches, with proper error handling.

### Incremental Delivery (Full Feature)

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo (Pydantic model support added)
4. Add User Story 3 → Test independently → Deploy/Demo (Validation/search added)
5. Add CLI → Deploy/Demo (Command-line tool available)
6. Polish phase → Final release

Each phase adds value without breaking previous functionality.

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (T001-T011)
2. Once Foundational is done:
   - Developer A: User Story 1 (T012-T018) - MVP priority
   - Developer B: User Story 2 (T019-T022) - Parallel to US1
   - Developer C: User Story 3 (T023-T027) - Parallel to US1/US2
3. Once US1 completes:
   - Developer D: CLI (T028-T032) - Can proceed immediately
4. Team: Polish phase together (T033-T040)

---

## Success Criteria Mapping

Tasks support all success criteria from spec.md:

- **SC-001** (Lookup <2s): T010 implements timeout handling, T012 uses async for performance
- **SC-002** (Invalid codes identified): T005 defines CodeNotFoundError, T014 validates input, T023 ensures clear errors
- **SC-003** (Partial search with limit): T016 implements partial match, T017 adds limit parameter
- **SC-004** (Graceful error handling): T005 defines exception hierarchy, T010 handles API failures, T031 adds CLI error messages
- **SC-005** (Multiple input formats): T012 accepts strings (US1), T019 accepts Pydantic models (US2)
- **SC-006** (95% success rate): T010 implements retry logic with exponential backoff
- **SC-007** (Clear error messages): T005 defines custom exceptions with helpful messages, T040 validates message clarity

---

## Notes

- **[P] tasks**: Different files, no dependencies, can run in parallel
- **[Story] label**: Maps task to specific user story for traceability
- **Test strategy**: Tests are optional for this feature. Can be added in Phase 7 if validation needs arise.
- **Constitution compliance**: 
  - Library-first: Core logic in src/entity_code_search/core/ and adapters/, CLI in separate cli/ directory (T028-T032)
  - Type annotations: T034 validates with mypy --strict
  - Extensibility: T009-T011 use Protocol pattern for future code sets
- **Commit frequency**: Commit after each task or logical group (e.g., after completing all models in Phase 2)
- **Checkpoints**: Use checkpoints to validate each user story independently before proceeding
- **API documentation**: library_api.md defines the public contract that implementation must satisfy
