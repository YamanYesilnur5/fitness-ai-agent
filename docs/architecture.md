# Architecture Specification

This document details the high-level architecture, system design, and decoupling boundaries for the Fitness AI Agent platform.

---

## Architectural Layers

To ensure long-term testability, modularity, and clean separation of concerns, the platform follows a strict **Layered Architecture**. Dependencies are unidirectional and may only point downwards:

```mermaid
graph TD
    App["Application Layer <br/> (API Routers, Schemas, DI)"] --> Domain["Domain Layer <br/> (Entities, Business Logic, Interfaces)"]
    Domain --> Infra["Infrastructure Layer <br/> (Database, LLMs, Caching)"]
    App --> Infra
```

### 1. Application Layer (`app/api/`, `app/schemas/`, `app/dependencies/`)
- **Responsibility**: Orchestrates application execution, handles HTTP requests and serialization, validates input data via Pydantic, and handles request-scoped lifecycles.
- **Dependency Rules**:
  - Web-specific dependencies (such as FastAPI, Uvicorn, and CORS middlewares) are restricted entirely to this layer.
  - Exposes REST endpoints and formats outputs to clients.
  - Coordinates dependency injection definitions.

### 2. Domain Layer (`app/domain/`)
- **Responsibility**: Houses the core business rules, entities, value objects, domain events, domain exceptions, and abstract service interfaces of the platform.
- **Sub-packages**:
  - `domain/shared/`: Reusable type definitions for custom IDs and timestamps.
  - `domain/common/`: Common exceptions and shared domain tools.
  - `domain/events/`: Core domain event classes mapping key system mutations.
  - `domain/user/`: Core `User` aggregate, user goals, and preference enums.
  - `domain/fitness/`: Workout plans, exercises, repetitions, sets, and planners.
  - `domain/nutrition/`: Meal logs, calories, macronutrient targets, and nutrition plans.
  - `domain/progress/`: Weight, height, step count snapshots, and progress analyzer.
  - `domain/conversation/`: Chat threads, message history, roles, and AI coach service interfaces.
- **Dependency Rules**:
  - **Framework Independence**: The domain layer is strictly independent of FastAPI, SQLAlchemy, databases, HTTP, and AI vendor SDKs (OpenAI, Gemini).
  - Interfaces are declared using Python `Protocol` structures, allowing infrastructure modules to implement them (Inversion of Control).

### 3. Infrastructure Layer (`app/core/`, database adapters, LLM clients)
- **Responsibility**: Provides concrete implementations for data storage, external API communication (e.g. Gemini/OpenAI SDKs), messaging, logging, and general utility tasks.
- **Dependency Rules**:
  - Implements the interface definitions defined by the Domain layer.
  - **No Business Logic**: Must contain strictly technical execution, serialization for storage, or protocol adapters.

---

## Architectural Boundaries & Decoupling Rules

All contributions must strictly adhere to the following architectural rules:

1. **FastAPI Decoupling**: Business/Domain logic must never depend directly on FastAPI-specific modules (e.g., do not pass `Request`, `Response`, or FastAPI dependencies into domain models/services).
2. **LLM Provider Decoupling**: The system must interact with LLM providers through a standard abstraction interface, preventing lock-in to any specific vendor's SDK.
3. **Infrastructure Abstraction**: Access database services, cache engines, vector stores, and external APIs only through abstract repositories or service interfaces.
4. **Downward Dependencies**: Lower layers must never import or reference higher layers.
5. **No Global State**: Ensure the codebase avoids mutable global state to maximize concurrency safety and simplify unit testing.

---

## Ubiquitous Language & Naming Philosophy

To maintain complete semantic alignment across APIs, prompts, database models, and the frontend, the codebase establishes a strict **Ubiquitous Language**. The following terms have exactly one canonical representation and must not be substituted with synonyms:

| Business Concept | Canonical Domain Name | Description |
| :--- | :--- | :--- |
| **User profile** | `User` | The central domain actor containing fitness profiles, age, and metrics. |
| **Fitness Objective** | `UserGoal` | Specific goals defined by type (e.g., `GoalType.WEIGHT_LOSS`), deadline, and targets. |
| **Workout Schedule** | `WorkoutPlan` | Structure representing targeted exercise sessions, durations, and sets. |
| **Movement** | `Exercise` | A reference item detailing category, primary muscle group, and instruction steps. |
| **Food Intake** | `Meal` | A logged meal entry detailing meal type, time, and macronutrients. |
| **Dietary Program** | `NutritionPlan` | Target thresholds representing daily calorie goals and macro distributions. |
| **Physical Measurement** | `ProgressSnapshot` | Tracked physical logs (weight, height, body fat, circumferences) at a point in time. |
| **Chat Session** | `Conversation` | A history log of text interactions between user and assistant. |
| **Coach Persona** | `Coach` | The abstract service executing context reasoning and chat generation. |

All database tables, JSON payloads, API endpoints, Pydantic schemas, and LLM prompt templates must strictly conform to these canonical names.

---

## Persistence Layer Architecture

The persistence layer follows **Ports & Adapters (Hexagonal Architecture)** to keep the Core Domain Layer decoupled from database details:

```mermaid
graph TD
    Domain[Domain Layer] -->|defines| Ports[Repository Interfaces & UoW]
    Infra[Infrastructure Layer] -->|implements| Adapters[SQLAlchemy Repositories & SQL UoW]
    Adapters -->|uses| Mappers[Data Mappers]
    Mappers -->|maps to| ORM[SQLAlchemy ORM Models]
    ORM -->|persisted in| DB[(Database SQLite/PostgreSQL)]
```

### 1. Ports (Domain Layer)
Declared in each domain package as Python `Protocol` interfaces:
- `UserRepository` and `GoalRepository` (in `domain/user/repository.py`)
- `WorkoutRepository` (in `domain/fitness/repository.py`)
- `NutritionRepository` (in `domain/nutrition/repository.py`)
- `MeasurementRepository` and `RecommendationRepository` (in `domain/progress/repository.py`)
- `ConversationRepository` (in `domain/conversation/repository.py`)

These interfaces deal exclusively with Domain Entities and value objects.

### 2. Unit of Work (Domain Port / Infra Adapter)
The transaction boundary is orchestrated by the `UnitOfWork` protocol (in `domain/common/unit_of_work.py`), implemented concretely using SQLAlchemy session transactions in `SQLAlchemyUnitOfWork` (in `infrastructure/database/unit_of_work.py`).
- Manages atomic commits, rollbacks, and boundary scoping.
- Ensures multiple repository operations run inside the same database transaction.

### 3. Data Mappers (Infrastructure Adapter)
Explicit mapping modules (in `infrastructure/database/mappers/`) isolate the DB schemas:
- Map domain aggregates into relational ORM rows (`to_orm`).
- Map relational columns and JSON fields back into rich domain models (`to_domain`).
- Prevent any leak of database implementation details (e.g. SQLAlchemy dependencies, foreign keys, table metadata) into the domain.

### 4. Adapters (Infrastructure Layer)
Concrete repository classes (in `infrastructure/database/repositories/`) implement the domain Protocols. They execute queries, database insertions, updates, and deletions using SQLAlchemy 2.0 Typed Mappings and ORM models (defined in `infrastructure/database/models/`).



