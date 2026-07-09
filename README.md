# Fitness AI Agent

A production-grade, AI-powered fitness coach designed to provide conversational coaching, automated workout planning, nutrition planning, progress tracking, and long-term user memory retention. The project is designed with a highly modular, feature-oriented architecture optimized for scalability, performance, and future multi-agent workflows.

---

## Architecture Overview

The system is split into two primary components:
1. **Backend**: A modular Python FastAPI service utilizing Pydantic v2 for data validation and SQLAlchemy 2.0 / Alembic for schema migrations.
2. **Frontend**: A future React + TypeScript single-page application.

### Key Architectural Pillars
Our codebase enforces these core philosophies to ensure long-term maintainability and robustness:
- **Feature-Oriented Architecture**: The backend codebase is organized strictly around domain features (e.g., `workouts`, `nutrition`, `users`, `memory`) rather than general layers, encouraging loose coupling and high cohesion.
- **Provider Abstraction**: A custom LLM integration layer provides a standard interface to easily swap or combine multiple LLM providers (e.g., Google Gemini, OpenAI, Anthropic) without altering domain services.
- **Modular Design**: Infrastructure and services are fully modular, allowing independent scaling, testing, and extension of different system domains.
- **Strong Typing**: Absolute type safety is enforced via strict static analysis (Mypy) across all schemas, service methods, and routing layers.
- **Production-First Engineering**: Quality standards (Ruff linting, formatting checks, CI validations) are integrated into the developer workflow from day one to guarantee deployment readiness.
- **RAG & Long-Term Memory**: Scalable memory services to store user preferences, historic performance, and historical discussions, preparing the system for advanced Retrieval-Augmented Generation (RAG).

---

## Repository Structure

```text
fitness-ai-agent/
├── .github/
│   └── workflows/
│       └── ci.yml             # GitHub Actions CI Configuration
├── backend/
│   ├── app/
│   │   ├── agents/            # Multi-agent workflow logic and coordinators
│   │   ├── chat/              # Conversational coaching module
│   │   ├── common/            # Shared utilities and configurations
│   │   ├── config/            # Application settings and environment parsing
│   │   │   └── settings.py
│   │   ├── core/              # Core infrastructure (logging, exceptions)
│   │   │   ├── exceptions.py
│   │   │   └── logging.py
│   │   ├── llm/               # LLM provider abstractions and wrapper code
│   │   ├── memory/            # Long-term user memory and context management
│   │   ├── nutrition/         # Nutrition planning and calorie tracking
│   │   ├── progress/          # User physical metrics and progress logs
│   │   ├── users/             # Authentication, profile, and user settings
│   │   ├── workouts/          # Workout generation and log processing
│   │   └── main.py            # FastAPI main entry point
│   ├── scripts/               # Development and operational scripts
│   ├── tests/                 # Test suite (unit, integration, and E2E)
│   ├── .env.example           # Local environment variables template
│   └── pyproject.toml         # Backend package, lint, format, and type configuration
├── database/                  # Alembic migrations and database seed files
├── docs/                      # Project documentation templates
│   ├── api.md
│   ├── architecture.md
│   └── engineering.md
├── frontend/                  # React + TypeScript web application
├── infra/                     # Infrastructure as Code (IaC) configuration
├── .editorconfig              # Multi-IDE layout and style configurations
├── .gitignore                 # Version control ignore definitions
├── .pre-commit-config.yaml    # Git hooks for code quality checks
├── LICENSE                    # Open-source MIT License
└── README.md                  # This developer guide
```

---

## Engineering Standards

To maintain high code quality and consistency across contributions, the repository enforces strict guidelines.

### Python Style Rules
We adhere closely to [PEP 8](https://peps.python.org/pep-0008/) naming conventions:
- **Files & Modules**: `snake_case` (e.g., `workout_service.py`)
- **Functions & Methods**: `snake_case` (e.g., `generate_plan()`)
- **Variables**: `snake_case` (e.g., `user_id`)
- **Classes**: `PascalCase` (e.g., `WorkoutRepository`)
- **Constants**: `UPPER_CASE` (e.g., `MAX_RETRIES`)
- **Private/Internal Members**: Prefix with a single underscore (e.g., `_build_prompt()`)

### Linting & Formatting
We use **Ruff** for fast linting and formatting. Ruff is configured in `backend/pyproject.toml` with the following rule sets:
- **Line Length**: Limit is strictly set to **100** characters.
- **Rules Activated**:
  - `E` / `W`: Pycodestyle (errors/warnings)
  - `F`: Pyflakes (logical lint errors)
  - `I`: Isort (import sorting)
  - `B`: Flake8-Bugbear (common bugs / design flaws)
  - `UP`: Pyupgrade (modern Python syntax suggestions)
  - `SIM`: Flake8-Simplify (code simplification suggestions)

### Type Checking
We enforce strict typing with **Mypy**. All new function and class definitions must include type hints. Mypy is run in strict mode (configured via `pyproject.toml`).

---

## Development Setup

### Prerequisites
- Python 3.12+
- Git

### Backend Setup
1. **Navigate to the backend directory**:
   ```bash
   cd backend
   ```

2. **Create a virtual environment**:
   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install --upgrade pip
   pip install -e ".[dev]"
   ```

4. **Install pre-commit hooks**:
   From the repository root directory, run:
   ```bash
   cd ..
   pre-commit install
   ```

Now, every commit will automatically trigger `ruff format`, `ruff check`, and `mypy`.

---

## Git Workflow

### Branching Strategy (GitHub Flow)
We follow the **GitHub Flow** branching model. All active development must be done on branches originating from the main branch:
- **Branch names** must be prefixed according to their purpose:
  - `feature/name-of-feature` - for new development
  - `bugfix/name-of-bug` - for fixing issues
  - `refactor/name-of-refactor` - for structural improvements
  - `docs/name-of-docs` - for editing or adding documentation

### Commit Conventions
We use the **Conventional Commits** specification. Commit messages must be formatted as:
`<type>(<scope>): <description>`

Common types:
- `feat`: A new feature
- `fix`: A bug fix
- `docs`: Documentation changes
- `refactor`: A code change that neither fixes a bug nor adds a feature
- `test`: Adding missing tests or correcting existing tests
- `style`: Changes that do not affect the meaning of the code (white-space, formatting, missing semi-colons, etc.)
- `perf`: A code change that improves performance
- `ci`: Changes to CI configuration files and scripts
- `chore`: Other changes that don't modify src or test files

---

## Future Roadmap

1. **Database Integration**: Initialize SQLAlchemy models and Alembic configurations.
2. **LLM Provider Layer**: Create base class abstractions and add the Google Gemini/OpenAI SDK integrations.
3. **Core Workout & Nutrition Services**: Build schema rules and engines for core business logic.
4. **Agent Orchestration**: Scaffolding multi-agent state machines to support reactive coaching workflows.
5. **Frontend Skeleton**: Scaffold the React + TypeScript frontend with Tailwind CSS.
