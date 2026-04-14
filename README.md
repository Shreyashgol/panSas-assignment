# Candidate Tracking API

This repository is a sample backend project that demonstrates:

- Python + FastAPI for REST APIs
- SQLAlchemy ORM for CRUD operations
- PostgreSQL as the primary database
- `pytest` + FastAPI `TestClient` for API testing
- Environment-based configuration using `.env`

The sample domain is a candidate tracking system where recruiters can create, view, update, and delete candidate records.

## Architecture

The project follows a simple layered architecture so each file has one clear responsibility.

```text
Client / API Consumer
        |
        v
FastAPI routes (main.py)
        |
        v
CRUD / service functions (crud.py)
        |
        v
SQLAlchemy models + session management (models.py, database.py)
        |
        v
PostgreSQL
```

### File Responsibilities

```text
.
├── main.py          # FastAPI routes and HTTP error handling
├── crud.py          # Database CRUD functions
├── models.py        # SQLAlchemy ORM models
├── schemas.py       # Pydantic request/response schemas
├── database.py      # Engine, session, Base, and DB dependency
├── test_main.py     # API tests using pytest and TestClient
├── requirements.txt # Python dependencies
└── .env.example     # Sample environment configuration
```

### Request Flow

1. A client sends an HTTP request to a FastAPI endpoint in `main.py`.
2. The route validates the incoming payload using Pydantic schemas from `schemas.py`.
3. The route obtains a database session from `database.py`.
4. The route calls a CRUD function in `crud.py`.
5. The CRUD function reads or writes `Candidate` records defined in `models.py`.
6. FastAPI serializes the ORM object back into the response schema.

## Tech Stack

- Python 3.11+
- FastAPI
- SQLAlchemy
- PostgreSQL
- psycopg2
- pytest

## Data Model

The sample application stores candidates in a single `candidates` table.

| Column | Type | Notes |
|---|---|---|
| `id` | integer | Primary key |
| `name` | string | Candidate name |
| `email` | string | Unique email address |
| `role_applied_for` | string | Role the candidate applied for |
| `status` | string | Hiring status, default is `Pending Review` |

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health-check endpoint |
| `POST` | `/candidates/` | Create a candidate |
| `GET` | `/candidates/` | List candidates |
| `GET` | `/candidates/{candidate_id}` | Fetch one candidate |
| `PUT` | `/candidates/{candidate_id}` | Update one candidate |
| `DELETE` | `/candidates/{candidate_id}` | Delete one candidate |

## Setup Instructions

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure PostgreSQL

Create a PostgreSQL database, then copy `.env.example` to `.env` and set your connection string:

```bash
cp .env.example .env
```

Example `.env`:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/candidate_tracking
```

### 4. Run the API

```bash
uvicorn main:app --reload
```

The API will be available at:

- `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Running Tests

Run the test suite with:

```bash
pytest -q
```

The tests do not depend on a live PostgreSQL database. They override the app dependency and use an in-memory SQLite database so tests stay fast and isolated.

## Example API Calls

### Create a candidate

```bash
curl -X POST "http://127.0.0.1:8000/candidates/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alice Developer",
    "email": "alice@example.com",
    "role_applied_for": "Backend Engineer",
    "status": "Pending Review"
  }'
```

### Get all candidates

```bash
curl "http://127.0.0.1:8000/candidates/"
```

### Update a candidate

```bash
curl -X PUT "http://127.0.0.1:8000/candidates/1" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "Interview Scheduled"
  }'
```

### Delete a candidate

```bash
curl -X DELETE "http://127.0.0.1:8000/candidates/1"
```

## Testing Strategy

The `test_main.py` file validates the main API behavior:

- health check response
- candidate creation
- duplicate email validation
- candidate listing
- single candidate fetch
- candidate update
- candidate deletion

This is a good baseline for small FastAPI services because it verifies the app from the HTTP layer down through the dependency injection and CRUD logic.

## Notes About Database Behavior

- PostgreSQL is the primary target database for this project.
- `DATABASE_URL` controls the runtime connection.
- For local environments where the PostgreSQL driver is not installed, `database.py` falls back to the local `app.db` SQLite file so the sample remains runnable.

For production-grade apps, you would usually add:

- Alembic migrations
- structured logging
- settings management with validation
- separate service and repository layers as the app grows
- Docker and CI pipelines

## Summary

This sample gives you a clean starting point for a FastAPI CRUD backend with:

- a clear route-to-database architecture
- PostgreSQL-ready configuration
- test coverage for core API workflows
- setup instructions you can follow immediately
