# Research Workflow Engine

> **Work in progress:** This repository is an evolving backend project. The API,
> PostgreSQL persistence, and an initial worker loop are implemented. Dataset
> processing is currently a placeholder, and reliability features such as
> retries and recovery are still planned.

## Overview

The Research Workflow Engine is a Python backend for submitting and tracking
dataset-processing tasks. It uses FastAPI for its HTTP API, PostgreSQL for
persistent task records, and a worker process that polls the database for work.

The goal is to build the task lifecycle incrementally, with clear boundaries
between the API, business logic, persistence, and task execution.

## Current Status

### Implemented

- Create, retrieve, and list tasks through the REST API.
- Validate task requests with Pydantic schemas.
- Persist tasks in PostgreSQL using SQLAlchemy and Alembic migrations.
- Claim the next pending task using PostgreSQL row locking with
  `SKIP LOCKED`, then update its status as the worker processes it.
- Unit tests for in-memory repository, service, and worker behavior, plus
  API-level and PostgreSQL repository tests.

### In Progress

- The dataset processor currently prints a message; it does not yet perform
  real dataset work or persist processing results.
- Retry policies, durable attempt tracking, and recovery of tasks left running
  after a worker crash are not implemented yet.
- Idempotency, production monitoring, and deployment hardening remain future
  work.

## Technology Stack

- **Runtime:** Python 3.11+
- **Web Framework:** FastAPI
- **Database:** PostgreSQL (with SQLAlchemy ORM)
- **Migrations:** Alembic
- **Validation:** Pydantic
- **Testing:** Pytest
- **Containerization:** Docker & Docker Compose

## Project Architecture

### Current Flow

```
Client -> FastAPI endpoint -> Task service -> PostgreSQL task record
                                              |
Worker polls and claims a pending task <------+
    -> placeholder processor
    -> update status to COMPLETED or FAILED
```

### Key Components

- **`app/main.py`** - FastAPI application and route handlers
- **`app/schemas.py`** - Pydantic models for request/response validation
- **`app/services/task_service.py`** - Business logic for task management
- **`app/db/`** - Database session management, SQLAlchemy models, and PostgreSQL repository
- **`app/workers/task_worker.py`** - Polls for and processes one task at a time
- **`app/services/dataset_processor.py`** - Current placeholder task processor
- **`alembic/`** - Database migration scripts

## Getting Started

### Prerequisites

- Python 3.11 or higher
- PostgreSQL 17 (or Docker for containerized setup)
- pip or similar package manager

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/cadenasl/research-workflow-engine.git
   cd research-workflow-engine
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   ```

   Activate it with `.venv\Scripts\Activate.ps1` in PowerShell, or
   `source .venv/bin/activate` on macOS/Linux.

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install sqlalchemy alembic "psycopg[binary]"
   ```

   The database dependencies are installed separately because the current
   `requirements.txt` does not yet list all of them.

4. **Create a `.env` file** in the project root with local development values:
   ```bash
   POSTGRES_PASSWORD=local-development-password
   POSTGRES_HOST=localhost
   POSTGRES_PORT=15432
   POSTGRES_DB=workflow_db
   ```

   Use a local-only password; do not commit `.env`.

5. **Start PostgreSQL and apply the database migration:**
   ```bash
   docker compose up -d db
   alembic upgrade head
   ```

6. **Start the API** in one terminal:
   ```bash
   uvicorn app.main:app --reload
   ```

7. **Start the worker** in another terminal:
   ```bash
   python -m app.workers.task_worker
   ```

The API is available at `http://localhost:8000`; interactive documentation is
at `http://localhost:8000/docs`.

## API Documentation

### Endpoints

#### Health Check
```http
GET /health
```
Returns the health status of the API.

**Response:**
```json
{
  "status": "healthy"
}
```

This endpoint reports that the API process is responding; it does not currently
check database readiness.

#### Create a Task
```http
POST /tasks
Content-Type: application/json

{
  "task_type": "process_dataset",
  "payload": {
    "dataset_id": "dataset-123",
    "operation": "validate"
  }
}
```

**Response (201 Created):**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_type": "process_dataset",
  "status": "PENDING",
  "payload": {
    "dataset_id": "dataset-123",
    "operation": "validate"
  },
  "created_at": "2026-12-06T23:50:39.084Z"
}
```

#### Retrieve a Task
```http
GET /tasks/{task_id}
```

**Response:**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_type": "process_dataset",
  "status": "PENDING",
  "payload": {
    "dataset_id": "dataset-123",
    "operation": "validate"
  },
  "created_at": "2026-12-06T23:50:39.084Z"
}
```

#### List All Tasks
```http
GET /tasks
```

**Response:**
```json
[
  {
    "task_id": "550e8400-e29b-41d4-a716-446655440000",
    "task_type": "process_dataset",
    "status": "PENDING",
    "payload": {
      "dataset_id": "dataset-123",
      "operation": "validate"
    },
    "created_at": "2026-12-06T23:50:39.084Z"
  }
]
```

### Task Types

- **`process_dataset`** - Validate or transform a dataset
  - Operations: `validate`, `transform`

## Development

### Running Tests

Run the unit tests:

```bash
python -m pytest tests/unit -m unit -v
```

The PostgreSQL repository integration tests require a separate database named
`workflow_test_db`. Create it once:

```bash
docker compose exec db psql -U workflow_user -d workflow_db -c "CREATE DATABASE workflow_test_db;"
```

Then, in PowerShell, point the integration-test fixture and Alembic at that
database and run the integration tests:

```powershell
$env:TEST_DATABASE_URL = "postgresql+psycopg://workflow_user:local-development-password@localhost:15432/workflow_test_db"
$env:POSTGRES_DB = "workflow_test_db"
alembic upgrade head
python -m pytest tests\integration -m integration -v
Remove-Item Env:POSTGRES_DB
```

The API endpoint tests use an in-memory repository override; the PostgreSQL
repository tests use `TEST_DATABASE_URL`. Keep test data isolated from
`workflow_db`.

### Database Migrations

Create a new migration:
```bash
alembic revision --autogenerate -m "Description of change"
```

Apply migrations:
```bash
alembic upgrade head
```

Revert last migration:
```bash
alembic downgrade -1
```

### Code Quality

Pytest is currently configured with `unit` and `integration` markers. CI
automation is planned, while Ruff and Mypy are configured for local validation.

Ruff is configured in `pyproject.toml` for linting and formatting. Mypy is
configured with a baseline type-checking level that can be tightened as the
codebase matures.

```powershell
ruff check .
ruff format --check .
mypy app
```

## Project Structure

```
research-workflow-engine/
├── alembic/              # Database migration scripts
│   └── versions/         # Individual migration files
├── app/
│   ├── main.py             # FastAPI application and routes
│   ├── schemas.py          # Pydantic request/response models
│   ├── services/           # Business logic and task processing
│   ├── workers/            # Background worker
│   ├── repositories/       # Repository protocol
│   ├── db/                 # Database configuration and models
│   └── dependencies.py    # Dependency injection setup
├── tests/
│   ├── unit/               # Isolated component tests
│   └── integration/        # API and PostgreSQL tests
├── compose.yaml         # Docker Compose configuration
├── requirements.txt     # Python dependencies
├── pyproject.toml       # Project metadata
└── readme.md            # This file
```

## Environment Variables

Create a `.env` file in the project root:

```env
POSTGRES_PASSWORD=your_secure_password
DATABASE_URL=postgresql://workflow_user:your_secure_password@localhost:15432/workflow_db
```

## Docker & Containerization

### Using Docker Compose

Start services:
```bash
docker compose up -d
```

Stop services:
```bash
docker compose down
```

View logs:
```bash
docker compose logs -f db
```

## Project Objectives

This project demonstrates practical software engineering and distributed system design concepts, including:

- **Separation of Concerns:** Clear layering (API → Service → Repository → DB)
- **Asynchronous Communication:** Decouple request handling from task execution
- **Horizontal Scalability:** Support multiple workers processing tasks in parallel
- **Reliable Job Execution:** Persistent state management and error handling
- **Maintainable Architecture:** Repository Pattern, dependency injection, and comprehensive testing

## Roadmap

### Phase 1: Core Foundation ✅
- [x] FastAPI REST API
- [x] PostgreSQL integration with SQLAlchemy
- [x] Task lifecycle management
- [x] Automated API testing
- [x] Database migrations with Alembic
- [x] Docker Compose setup

### Phase 2: Async & Reliability (In Progress)
- [ ] Background task workers (Celery or RQ)
- [ ] Task queue implementation
- [ ] Retry logic and exponential backoff
- [ ] Task status notifications
- [ ] Error logging and monitoring

### Phase 3: AI Integration (Planned)
- [ ] LangGraph-powered agent
- [ ] Natural language task inspection
- [ ] Intelligent result retrieval
- [ ] Interactive task monitoring

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Write tests for new functionality
4. Ensure all tests pass (`pytest`)
5. Commit with clear messages
6. Push to your branch
7. Open a pull request

## Project Status

🚧 **Currently under active development.**

**Completed:** Core API functionality, database integration, automated API testing, Docker Compose setup.

**In Progress:** Asynchronous workers, task queue integration, reliability mechanisms.

**Upcoming:** AI agent integration, advanced monitoring, horizontal scaling optimizations.

## License

MIT License - See LICENSE file for details

## Questions or Feedback?

Feel free to open an issue or start a discussion in the repository!