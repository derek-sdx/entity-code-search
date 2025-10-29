<!--
SYNC IMPACT REPORT
==================
Version change: [TEMPLATE] → 1.0.0
Initial constitution ratification for entity-code-search project.

Modified principles:
- Defined 4 core principles: Conceptual Simplicity, Library-First Architecture, 
  Python Tooling Integration, Extensible Codebase Design

Added sections:
- Technical Standards (Python 3.13+, uv, type annotations, Typer CLI)
- Development Workflow (testing, commit standards, contribution policy)

Removed sections: None (first version)

Templates requiring updates:
- ✅ .specify/templates/plan-template.md - UPDATED
  * Technical Context: Added Python 3.13+, uv, Typer, pytest references
  * Constitution Check: Added concrete checklist based on 4 principles
  * Project Structure: Updated default structure to library-first with entity_code_search package
- ✅ .specify/templates/spec-template.md - No changes needed (framework agnostic)
- ✅ .specify/templates/tasks-template.md - UPDATED
  * Path Conventions: Changed from "single project" to "library-first project"
  * Setup tasks: Added uv, Python 3.13+, Ruff references
- ✅ .claude/commands/*.md - Verified (no agent-specific references, constitution references correct)

Follow-up TODOs: None
-->

# Entity Code Search Constitution

## Core Principles

### I. Conceptual Simplicity

The system MUST prioritize conceptual clarity over feature richness. This principle is non-negotiable.

- Each component has a single, well-defined purpose
- Favor straightforward implementations over clever abstractions
- Documentation explains *why* before *how*
- New features require justification: does this truly simplify the user's workflow?

**Rationale**: This tool exists as a convenience for quick lookups. Complexity obscures utility. Simple systems are maintainable, teachable, and trustworthy.

### II. Library-First Architecture

All functionality MUST be implemented as library code with minimal coupling to CLI concerns.

- Core logic resides in importable modules (`src/entity_code_search/`)
- CLI layer (`src/entity_code_search/cli/`) is a thin wrapper using Typer
- Library functions are independently testable without CLI instantiation
- Public API is designed for programmatic use, not just command-line ergonomics

**Rationale**: Python developers integrate libraries into diverse contexts—web backends, notebooks, automation scripts. A library-first approach maximizes reusability and enables the CLI as one interface among many.

### III. Python Tooling Integration

The system MUST integrate seamlessly with modern Python web backend tooling and workflows.

- Expose clean Python APIs that work naturally with FastAPI, Django, Flask, etc.
- Support async/await patterns where I/O-bound operations occur
- Provide serialization-friendly data structures (dataclasses, Pydantic models)
- Minimize dependencies; prefer standard library where feasible

**Rationale**: Backend teams adopt tools that fit their stack. Interoperability reduces friction and accelerates integration.

### IV. Extensible Codebase Design

Adding new codebases for search MUST be straightforward and require minimal boilerplate.

- Define clear interfaces/protocols for codebase adapters
- Document the "add a new codebase" workflow with examples
- Plugin or registry pattern for codebase providers
- Each codebase implementation is independent and testable

**Rationale**: Value grows with coverage. If adding Python, Rust, JavaScript, or domain-specific languages requires deep system rewrites, adoption stalls. Extensibility is a design constraint, not an afterthought.

## Technical Standards

**Language**: Python 3.13+  
**Package Manager**: `uv` (modern, fast dependency resolution)  
**Type Annotations**: Mandatory for all public functions and classes  
**CLI Framework**: Typer (for the thin CLI layer over library code)  
**Testing**: pytest with contract and integration tests for critical paths  
**Code Quality**: Ruff for linting/formatting

## Development Workflow

### Contribution Policy

- Any committer with a **@smarterdx.com** email address may contribute
- All contributions require:
  - Type annotations on new functions/classes
  - Updated documentation if public API changes
  - Tests for new library functionality (CLI wrappers exempt if logic tested at library level)

### Commit Standards

- Atomic commits with clear, imperative messages (e.g., "Add PostgreSQL codebase adapter")
- Changes that alter public API MUST be noted in commit message body

### Testing Requirements

- Library functions: Unit tests required
- Critical user journeys: Integration tests required
- CLI commands: Smoke tests or quickstart validation sufficient (business logic tested at library level)

## Governance

This constitution governs all architectural and workflow decisions for the entity-code-search project.

**Amendment Process**:
1. Propose changes via pull request with rationale
2. Constitution changes require review by at least one other @smarterdx.com committer
3. Breaking changes to principles require updating dependent documentation (spec/plan/tasks templates)

**Versioning Policy**:
- **MAJOR**: Removal or fundamental redefinition of a core principle
- **MINOR**: Addition of a new principle or section
- **PATCH**: Clarifications, wording improvements, technical standard updates

**Compliance**: All pull requests should self-certify alignment with Core Principles in the PR description. Reviewers verify constitutional compliance during code review.

**Version**: 1.0.0 | **Ratified**: 2025-10-29 | **Last Amended**: 2025-10-29
