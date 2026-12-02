# TaskFlow — Distributed Job Processing Backend

## Overview

TaskFlow is a distributed, asynchronous job-processing backend designed to support long-running data-processing tasks and automated research workflows.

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
- **Containerization:** Support consistent development environments using Docker.
- **AI Integration:** Planned LangGraph-powered agent for inspecting task statuses, retrieving results, and explaining findings.

## Technology Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Pydantic
- Pytest
- Docker
- LangGraph (planned)

## Project Objectives

This project demonstrates practical software engineering and distributed system design concepts, including separation of concerns, asynchronous communication, horizontal scalability, reliable job execution, and maintainable backend architecture.

## Project Status

🚧 Currently under active development. Core API functionality, database integration, and automated API testing have been established, with asynchronous workers, reliability mechanisms, and AI integration under development.