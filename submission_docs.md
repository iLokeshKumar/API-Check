# Project Submission Documentation

## 1. Problem Understanding & Assumptions
The task was to build a REST API bridging a local database and an external service. My interpretation focused on robust state management and error handling, ensuring the system remains stable even if the external API fails.

**Assumptions**:
- GitHub's public API is sufficient for the use case.
- Rate limiting is the primary external failure mode to handle.
- Data consistency (username uniqueness) is enforced at the database level.

## 2. High-Level Design & Architecture
The application uses a **Layered Architecture**:
1.  **API Layer (`app/api`)**: Handles HTTP requests, validation (Pydantic), and response formatting.
2.  **Service Layer (`app/services`)**: Encapsulates external API communication (`GitHubService`).
3.  **Data Layer (`app/models`, `app/core`)**: Manages database connections and ORM mapping (SQLModel/SQLAlchemy).

**Why FastAPI?**: For its native async support, performance, and automatic Swagger documentation.
**Why SQLModel?**: To reduce code duplication between Pydantic schemas and SQLAlchemy models.

## 3. Database Schema
- **Profiles Table**:
    - `id` (PK)
    - `username` (Unique Index)
    - `followers`, `public_repos` (Cached external data)
    - `impact_score` (Computed business metric)
    - `notes` (User-editable)

## 4. Data Flow Explanation
**Example: Import User Flow**
1.  Client POSTs `/profiles/octocat`.
2.  Route Handler validation executes (username string).
3.  DB accessed to ensure `octocat` doesn't exist.
4.  `GitHubService` calls `api.github.com/users/octocat`.
5.  If success, JSON returned.
6.  Route Handler calculates `impact_score = followers * 1.5 + repos`.
7.  New `Profile` object created and persisted to Postgres.
8.  201 Created response returned.

## 5. Error Handling & Resilience strategy
- **External Failures**: Wrapped in `HTTPException(503)` to inform client clearly it's an upstream issue.
- **Rate Limits**: Specifically checks for 403 from GitHub and provides a helpful error message.
- **Validation**: Strict Type checking prevents bad data entering the system.

## 6. Testing Strategy
- **Unit Tests**: Not strictly separated in this small scope, but logic like score calculation is verified via integration flows.
- **Integration Tests**: Used `pytest` with `TestClient` and `aiosqlite` (in-memory) to test the full HTTP stack without needing a running Postgres instance during CI/Test.
- **Mocking**: `unittest.mock.patch` used to mock `GitHubService.get_user_profile` to enforce deterministic responses and avoid external network calls.

## 7. Trade-offs & Improvements
- **Resilience (Implemented)**: Added `pool_pre_ping=True` to handle serverless DB connection drops (Neon.tech), ensuring 24/7 reliability without manual restarts.
- **Usability (Implemented)**: Enforced strict case-insensitivity. Usernames are normalized to lowercase on ingress to prevent duplicate records and 404 confusion.
- **Trade-off**: Used `aiosqlite` for consistency in tests vs `asyncpg` in prod. **Improvement**: Run tests against a real containerized Postgres for 100% parity.
- **Trade-off**: Simple score calculation. **Improvement**: Add background jobs (Celery/Arq) to refresh profiles periodically.
- **Limitation**: No authentication for the API itself. **Improvement**: Add JWT (OAuth2) for API security.
