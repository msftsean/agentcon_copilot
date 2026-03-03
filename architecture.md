# ���️ Architecture — City Service Request Tracker

Technical architecture details for the AgentCon NYC Copilot Workshop application.

---

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                  (Browser - FastAPI Docs /docs)                 │
└───────────────────────────────┬─────────────────────────────────┘
                                │ HTTP/HTTPS
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FASTAPI APPLICATION                        │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐   │
│  │   Routing    │  │  Middleware  │  │  Exception Handler │   │
│  │  (main.py)   │  │   (CORS)     │  │                    │   │
│  └──────┬───────┘  └──────────────┘  └────────────────────┘   │
│         │                                                       │
│         ▼                                                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │               REQUEST VALIDATION LAYER                  │   │
│  │  ┌────────────┐  ┌─────────────┐  ┌────────────────┐  │   │
│  │  │  Pydantic  │  │   Schema    │  │  Input         │  │   │
│  │  │  Models    │  │  Validation │  │  Sanitization  │  │   │
│  │  │(models.py) │  │             │  │  (XSS/SQLi)    │  │   │
│  │  └────────────┘  └─────────────┘  └────────────────┘  │   │
│  └─────────────────────────────────────────────────────────┘   │
│         │                                                       │
│         ▼                                                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │               BUSINESS LOGIC LAYER                      │   │
│  │  ┌───────────────────────────────────────────────────┐  │   │
│  │  │  CRUD Operations (crud.py)                        │  │   │
│  │  │  - create_request()                               │  │   │
│  │  │  - get_request_by_id()                            │  │   │
│  │  │  - get_all_requests()  [filtering + pagination]   │  │   │
│  │  │  - update_request_status()                        │  │   │
│  │  │  - delete_request()                               │  │   │
│  │  │  - count_requests_by_status()                     │  │   │
│  │  └───────────────────────────────────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────┘   │
│         │                            │                         │
│         ▼                            ▼                         │
│  ┌──────────────────┐      ┌─────────────────────────┐        │
│  │  Security Layer  │      │  Azure OpenAI (Bonus)   │        │
│  │  (security.py)   │      │  - summarize_requests() │        │
│  │  - JWT Auth      │      │  - GPT-4 integration    │        │
│  │  - Rate Limiting │      └─────────────────────────┘        │
│  │  - Input Valid.  │                                         │
│  └──────────────────┘                                         │
│         │                                                       │
└─────────┼───────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DATA PERSISTENCE LAYER                     │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                   SQLite Database                        │   │
│  │  ┌────────────────────────────────────────────────────┐  │   │
│  │  │  service_requests TABLE                            │  │   │
│  │  │  ├── id (INTEGER PRIMARY KEY AUTOINCREMENT)        │  │   │
│  │  │  ├── title (TEXT NOT NULL)                         │  │   │
│  │  │  ├── description (TEXT NOT NULL)                   │  │   │
│  │  │  ├── category (TEXT NOT NULL, default: 'other')    │  │   │
│  │  │  ├── status (TEXT NOT NULL, default: 'pending')    │  │   │
│  │  │  ├── priority (TEXT NOT NULL, default: 'medium')   │  │   │
│  │  │  ├── citizen_name (TEXT NOT NULL)                  │  │   │
│  │  │  ├── citizen_email (TEXT NOT NULL)                 │  │   │
│  │  │  ├── address (TEXT NOT NULL)                       │  │   │
│  │  │  ├── phone (TEXT, nullable)                        │  │   │
│  │  │  ├── created_at (TEXT, default: datetime('now'))   │  │   │
│  │  │  ├── updated_at (TEXT, nullable)                   │  │   │
│  │  │  ├── resolved_at (TEXT, nullable)                  │  │   │
│  │  │  ├── assigned_to (TEXT, nullable)                  │  │   │
│  │  │  ├── notes (TEXT, nullable)                        │  │   │
│  │  │  └── INDEXES: status, category, created_at        │  │   │
│  │  └────────────────────────────────────────────────────┘  │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Details

### 1. FastAPI Application Layer (`src/main.py`)

- RESTful API with automatic OpenAPI/Swagger documentation at `/docs`
- CORS middleware configured for cross-origin requests
- Structured error handling with proper HTTP status codes
- Async request handling

**Endpoints:**

| Method | Path | Description | Status |
|--------|------|-------------|--------|
| GET | `/` | Health check | Complete |
| POST | `/requests` | Create service request | Starter |
| GET | `/requests/{id}` | Get request by ID | Starter |
| GET | `/requests` | List with filters | Starter |
| PATCH | `/requests/{id}/status` | Update status | Starter |
| DELETE | `/requests/{id}` | Delete request | Starter |
| GET | `/requests/stats/summary` | Analytics | Starter |
| POST | `/summarize` | AI summary (bonus) | Exercise 4 |

### 2. Validation Layer (`src/models.py`)

Pydantic v2 models providing:
- **Type safety**: Automatic type coercion and validation
- **Schema enforcement**: Required fields, min/max lengths, enum constraints
- **XSS prevention**: Field validators strip HTML tags and script content
- **Email validation**: Uses Pydantic's `EmailStr` type
- **Phone validation**: Custom regex-based format checking

**Models:**
- `ServiceRequestCreate` — Input schema for new requests
- `ServiceRequestResponse` — Output schema with all fields
- `ServiceRequestUpdate` — Partial update schema
- `StatusUpdate` — Status change payload
- Enums: `StatusEnum`, `PriorityEnum`, `CategoryEnum`

### 3. Business Logic Layer (`src/crud.py`)

Separation of concerns pattern:
- API endpoints handle HTTP concerns (status codes, headers)
- CRUD functions handle data operations (SQL queries, transactions)
- Database module handles connection management

**Functions:**
- `create_request()` — INSERT with parameterized query
- `get_request_by_id()` — SELECT by primary key
- `get_all_requests()` — Dynamic query building with filters + pagination
- `update_request_status()` — UPDATE with timestamp management
- `delete_request()` — DELETE with existence check
- `count_requests_by_status()` — Aggregation for analytics

### 4. Data Persistence (`src/database.py`)

- **SQLite**: Embedded, zero-config, no external dependencies
- **Context manager**: `get_db()` handles connect/commit/rollback/close
- **Row factory**: Returns dictionaries instead of tuples
- **WAL mode**: Better concurrent read performance
- **Auto-initialization**: Database created on first import

### 5. Security Layer (`src/security.py`)

Educational security patterns:
- **Input sanitization**: Strip HTML/script tags (XSS prevention)
- **Email domain validation**: Block disposable email services
- **JWT authentication stubs**: Token create/verify patterns for discussion
- **Rate limiting**: In-memory rate limiter pattern with sliding window

### 6. Azure OpenAI Integration (Bonus)

- **SDK**: `openai` package with Azure configuration
- **Pattern**: Structured prompt → JSON response
- **Use case**: Summarize multiple service requests
- **Bridge concept**: Code generation → AI integration → Agentic AI

---

## Data Flow

```
Client Request
    │
    ▼
FastAPI Router (main.py)
    │
    ├── Pydantic validates request body (models.py)
    │   └── Field validators sanitize input (XSS prevention)
    │
    ├── Route handler calls CRUD function (crud.py)
    │   └── CRUD opens DB connection (database.py)
    │       └── Executes parameterized SQL (SQLi prevention)
    │           └── Returns dict via row_factory
    │
    ├── Route handler returns Response
    │   └── Pydantic serializes to JSON (models.py)
    │
    └── FastAPI sends HTTP response with status code
```

---

## Testing Architecture

```
pytest
    │
    ├── Fixtures (conftest / test_api.py)
    │   ├── setup_test_db → Creates temp SQLite per test
    │   ├── client → FastAPI TestClient
    │   └── sample_request → Valid request payload
    │
    ├── Test Categories
    │   ├── Smoke tests (health check)
    │   ├── CRUD tests (create, read, update, delete)
    │   ├── Validation tests (bad email, missing fields)
    │   ├── Security tests (XSS payloads)
    │   └── Edge case tests (non-existent IDs, pagination)
    │
    └── Test Isolation
        └── Each test gets a fresh database (no state leakage)
```

---

## Security Considerations

See [docs/SECURITY_COMPLIANCE.md](docs/SECURITY_COMPLIANCE.md) for full details.

| Threat | Mitigation | Location |
|--------|-----------|----------|
| SQL Injection | Parameterized queries (`?` placeholders) | crud.py |
| XSS | HTML tag stripping in Pydantic validators | models.py |
| Secrets in code | `.env` file + `.gitignore` | .env.sample |
| Denial of Service | Rate limiting pattern | security.py |
| Authentication bypass | JWT patterns (stubs) | security.py |
| Data exposure | Pydantic response models filter fields | models.py |
