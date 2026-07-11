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

---

## Data Ingestion Layer Architecture

The Data Ingestion Layer imports fitness and health data from external sources (e.g., CSV, manual client entries, and eventually Apple Health, Bevel, Google Sheets) and maps them cleanly into canonical domain objects before saving them via the repository interfaces.

```mermaid
graph TD
    Source["External Source (CSV, API, Sheets)"] -->|Raw Record| Adapter["Source Adapter <br/> (Adapter Pattern & Capabilities)"]
    Adapter -->|Authorize / Fetch| Pipeline["Ingestion Pipeline <br/> (Orchestrator)"]
    Pipeline -->|Save copy| Audit["Raw Payload Storage <br/> (Audit Logs)"]
    Pipeline -->|Call normalize| Normalizer["Normalization Layer <br/> (Domain conversion)"]
    Normalizer -->|Domain Object| Validator["Validation Layer <br/> (In-bounds & User check)"]
    Validator -->|Validated Domain| Deduplicator["Duplicate Detection Layer <br/> (Idempotent Check)"]
    
    Deduplicator -->|New Record| RepoSave["Repository -> Save Record"]
    Deduplicator -->|Changed Record| RepoUpdate["Repository -> Update & Increment Version"]
    Deduplicator -->|Unchanged Record| RepoSkip["Skip Record"]

    RepoSave --> Pipeline
    RepoUpdate --> Pipeline
    RepoSkip --> Pipeline

    Pipeline -->|Update statistics| JobMgr["Import Job Manager <br/> (ImportJob logs)"]
```

### 1. Adapter Pattern (`adapters/`)
All external integrations implement the `SourceAdapter` base class. This abstracts the details of:
- **`authenticate()`**: authenticates with external APIs or verifies path configs.
- **`fetch()`**: pulls batch records from the source.
- **`normalize()`**: delegates to the Normalization layer.
- **`validate()`**: runs adapter-level schema validation checks.
- **`capabilities`**: returns `SourceCapabilities` (e.g. `supports_historical_import`, `supports_real_time_updates`), letting the pipeline orchestrate the sync logic dynamically without source-specific conditional logic.

### 2. Normalization Layer (`normalizers/`)
Transforms heterogeneous external payloads into canonical Domain objects (e.g. `SleepRecord`, `ProgressSnapshot`). This acts as an anti-corruption boundary, ensuring external schemas never leak into the Core Domain or Persistence layers.

### 3. Validation Layer (`validators/`)
Performs business constraint validation on the normalized domain objects (e.g., checking that sleep stage durations sum to total sleep time, or verifying that physical measurements are within realistic bounds). It also verifies that the target user exists in the database. Validation failures are logged and skipped, preventing database corruption.

### 4. Duplicate Detection (`pipeline/deduplicate.py`)
Provides a reusable idempotency strategy. If a record already exists:
- If fields are identical, the import is skipped (`DUPLICATE_NO_CHANGE`).
- If fields differ, the database record is updated (`DUPLICATE_CHANGED`), incrementing the `version` field.
- If no record matches, it is inserted as a new entry (`NEW`).

### 5. Ingestion Pipeline (`pipeline/pipeline.py`)
Orchestrates the lifecycle sequentially. It:
1. Performs adapter authentication.
2. Creates an `ImportJob` log.
3. Fetches raw data from the adapter.
4. For each raw record, computes a SHA-256 checksum and saves it to `RawPayloadStorage`.
5. Normalizes, validates, and checks for duplicates.
6. Persists/updates records using domain repositories wrapped in `UnitOfWork` transactions.
7. Logs job metrics and updates the database job status (`COMPLETED` or `FAILED`).




