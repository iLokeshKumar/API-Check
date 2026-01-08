# GitHub Profile Analyzer API

A robust REST API service built with **FastAPI** and **PostgreSQL** that bridges a local database and the GitHub API. It allows users to import GitHub profiles, calculates an arbitrary "impact score" based on public metrics, and allows local management of these profiles.

## 1. Problem Understanding & Assumptions

### Interpretation
The goal is to build a service that acts as an intermediary or cache with added logic. It's not just a proxy; it stores state (profiles) and performs business logic (impact score calculation) while ensuring data consistency and strict validation.

### Use Case
**"GitHub User Impact Analyzer"**: A tool for recruiters or dev-tool builders to track interesting GitHub users and annotate them with local notes.

### Assumptions
- **Public Data**: We only access public GitHub data. No OAUTH user authentication is implemented for the end-user (service-to-service auth via `GITHUB_TOKEN` is optional for rate limits).
- **Unauthenticated Usage**: The API can be used without a GitHub token, subject to GitHub's 60 requests/hour limit.
- **Impact Score Logic**: A simple heuristic: `(followers * 1.5) + public_repos`.
- **Database**: PostgreSQL is the source of truth for "known" profiles.

## 2. Design Decisions

### Database Schema
We use **SQLModel** (SQLAlchemy + Pydantic) for a unified model definition.
- **Table `profiles`**:
    - `username` (Indexed, Unique): The natural key for lookups.
    - `impact_score`: Stored to avoid recalculating on every read (assuming it's a "snapshot" at import time).
    - `notes`: A local-only field for user annotations.

### Project Structure
Follows a modular, domain-driven style:
- `app/api/`: Route handlers (Controllers).
- `app/services/`: Business logic and external integrations (Service Layer).
- `app/models/`: Data structures (DTOs & ORM).
- `app/core/`: Configuration and DB setup.

### Validation Logic
- **Input/Output**: Strictly typed Pydantic models (`ProfileCreate`, `ProfileRead`, `ProfileUpdate`).
- **Conflict Handling**: valid HTTP 409 when trying to import an existing user.
- **Type Safety**: Use of Python type hints throughout.

### External API Design
- **Client**: Uses `httpx` (Async) for non-blocking I/O.
- **Failures**: Handles `404 Not Found` (propagated to user) and `403 Rate Limit` (returns 503 Service Unavailable).

## 3. Solution Approach

1.  **POST `/profiles/{username}`**:
    - Checks DB for existence.
    - Calls GitHub API.
    - Computes Score.
    - Saves to DB.
2.  **GET `/profiles/{username}`**:
    - Reads from DB.
3.  **PUT `/profiles/{username}`**:
    - Updates local `notes` field.
4.  **DELETE `/profiles/{username}`**:
    - Removes from DB.

## 4. Error Handling Strategy

- **Global Exceptions**: FastAPI's default exception handlers combined with specific `HTTPException` raises.
- **3rd Party Failures**: If GitHub is down or rate-limited, we return `503 Service Unavailable` rather than crashing.
- **Database Errors**: `asyncpg` connection issues would raise 500s (handled by server).

## 5. How to Run the Project

### Prerequisites
- Python 3.10+
- PostgreSQL (running locally or via Docker/Neon)

### Setup

1.  **Clone & Install**
    ```bash
    git clone https://github.com/your-repo/project.git
    cd project
    pip install -e .
    ```

2.  **Environment Variables**
    Copy `.env.example` to `.env` and update `DATABASE_URL`:
    ```bash
    cp .env.example .env
    # Example: DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/dbname
    ```

3.  **Run Server**
    ```bash
    uvicorn app.main:app --reload
    ```
    The database tables will be created automatically on startup.

4.  **Test**
    ```bash
    pytest tests -v
    ```

### Example Usage
**Import a Profile:**
```bash
curl -X POST "http://localhost:8000/profiles/tiangolo"
```

**Get Documentation:**
Visit [http://localhost:8000/docs](http://localhost:8000/docs).
