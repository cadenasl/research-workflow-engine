# Research Workflow Engine — Distributed Job Processing Backend

## Overview

The Research Workflow Engine is a distributed, asynchronous job-processing backend designed to support long-running data-processing tasks and automated research workflows.

Built with Python, FastAPI, and PostgreSQL, the system follows an event-driven architecture that decouples API requests from task execution. Clients can submit jobs through RESTful endpoints, while background workers independently process tasks and update their execution status.

The project focuses on scalable backend architecture, reliable task execution, fault tolerance, data persistence, and distributed system design principles.

## Key Features

- **RESTful API:** Submit jobs, retrieve task details, and monitor execution status.
- **Asynchronous Processing:** Decouple incoming requests from long-running operations using message queues and background workers.
- **Persistent Storage:** Manage task metadata, execution states, and results using PostgreSQL.
- **Task Lifecycle Management:** Track jobs through pending, running, completed, and failed states.
- **Fault Tolerance:** Support automated retries and graceful failure handling.
- **Idempotency:** Prevent duplicate task execution and unintended side effects.
- **Database Migrations:** Manage database schema evolution with Alembic.
- **Automated Testing:** Validate API behavior and backend functionality using Pytest.
- **Containerization:** Support consistent development environments using Docker Compose.
- **AI Integration:** Planned LangGraph-powered agent for inspecting task statuses, retrieving results, and explaining findings.

## Technology Stack

- **Runtime:** Python 3.11+
- **Web Framework:** FastAPI 0.162.6
- **Database:** PostgreSQL 17 (with SQLAlchemy ORM)
- **Migrations:** Alembic
- **Validation:** Pydantic 2.14.3
- **Testing:** Pytest 9.2.0
- **Containerization:** Docker & Docker Compose
- **HTTP Client:** HTTPX
- **Task Queue:** (Planned - Celery or RQ)
- **AI Agent:** (Planned - LangGraph)

## Project Architecture

### High-Level Flow

```
Client Request
    ↓
FastAPI Endpoint
    ↓
Task Service (Business Logic)
    ↓
PostgreSQL (Persistence)
    ↓
Background Worker (Planned)
    ↓
Task Completion / Status Update
```

### Key Components

- **`app/main.py`** - FastAPI application and route handlers
- **`app/schemas.py`** - Pydantic models for request/response validation
- **`app/services/task_service.py`** - Business logic for task management
- **`app/db/`** - Database session management and SQLAlchemy models
- **`app/repositories/`** - Data access layer (Repository Pattern)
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
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and set POSTGRES_PASSWORD
   ```

5. **Start PostgreSQL (using Docker Compose):**
   ```bash
   docker compose up -d
   ```

6. **Run database migrations:**
   ```bash
   alembic upgrade head
   ```

7. **Start the development server:**
   ```bash
   uvicorn app.main:app --reload
   ```

   The API will be available at `http://localhost:8000`
   
   Interactive API documentation: `http://localhost:8000/docs`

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
  "status": "pending",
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
  "status": "pending",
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
    "status": "pending",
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

```bash
pytest                 # Run all tests
pytest -v              # Verbose output
pytest tests/test_tasks.py  # Run specific test file
pytest -k "test_create"     # Run tests matching pattern
```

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

The project uses Pytest for testing. Future enhancements may include:
- Linting with Ruff or Black
- Type checking with Mypy
- Code coverage reporting

## Project Structure

```
research-workflow-engine/
├── alembic/              # Database migration scripts
│   └── versions/         # Individual migration files
├── app/
│   ├── main.py          # FastAPI application and routes
│   ├── schemas.py       # Pydantic request/response models
│   ├── services/        # Business logic layer
│   ├── repositories/    # Data access layer
│   ├── db/              # Database configuration and models
│   └── dependencies.py  # Dependency injection setup
├── tests/               # Automated test suite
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