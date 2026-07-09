# Engineering Standards and Guidelines

This document serves as the guide for engineers contributing to the Fitness AI Agent codebase.

---

## Branching Strategy

*Template: Define the Git branching conventions (GitHub Flow, naming prefixes like `feature/`, `bugfix/`, `refactor/`), PR workflow rules, and branch protection configurations.*

---

## Formatting

*Template: Outline rules for automated code formatting (Ruff, line lengths, style profiles), configurations for local text editors, and formatting verification in CI.*

---

## Linting

*Template: Document automated lint check standards, rules deactivated/activated, how to suppress specific warnings, and lint checks execution in CI.*

---

## Type Checking

*Template: Document static type checking rules (strict Mypy settings), standard types, generic classes definitions, and how to resolve complex type casting.*

---

## Commit Conventions

*Template: Detail the Conventional Commits structure, formatting requirements, scope definitions, and hook configurations enforcing standard commit messages.*

---

## Code Review Guidelines

*Template: Define pull request templates, review SLAs, reviewer requirements (minimum approvals, CI status requirements), and etiquette for constructive reviews.*

---

## Architectural Rules

All contributions must strictly follow these eight architectural rules to ensure system scalability and clean codebase separation:

1. **FastAPI Decoupling**: Business logic must never depend directly on FastAPI (e.g., do not pass `Request` or FastAPI-specific objects into domain services).
2. **LLM Provider Decoupling**: Business logic must never depend directly on any specific LLM provider's SDK.
3. **Infrastructure Abstraction**: External services (LLMs, databases, vector stores, cloud services, etc.) must always be accessed through abstraction layers (e.g., interfaces or abstract base classes).
4. **Code Organization**: Shared code belongs in `common/`, while domain-specific code belongs inside its own feature package (e.g., `workouts/`, `nutrition/`).
5. **Centralized Configuration**: Configuration must only be accessed through the centralized `settings` object.
6. **Loose Coupling**: New features should be implemented as independent modules with minimal coupling.
7. **Dependency Injection**: Prefer dependency injection over global state or manual instantiation.
8. **Infrastructure Independence**: Keep domain logic independent from infrastructure to maximize testability and allow clean mocking.
