# FastAPI + SQLModel + PostgreSQL (Neon) - Best Practices & Decision Notes

**Date:** 2026-01-15
**Model:** Claude Haiku 4.5
**Research Focus:** Connection strings, async/sync engines, migrations, indexing, testing strategies

---

## Executive Summary

This document captures research-backed decisions for building a production-ready FastAPI + SQLModel + PostgreSQL (Neon serverless) stack. Key themes: async-first design, connection pooling for serverless, Alembic migrations, strategic indexing on user_id, and test isolation with SQLite in-memory.

---

## 1. Connection String Format & Configuration

### 1.1 Neon Connection String Format

**Format:**
```
postgresql://username:password@host.neon.tech:5432/dbname
```

**Components:**
- **Username:** Default is `neondb_owner` or custom role
- **Password:** Secure credential (use `.env`)
- **Host:** Format `*.neon.tech` (serverless endpoint)
- **Port:** Standard PostgreSQL port 5432
- **Database:** Default `neondb` or custom name

**Example:**
```python
# .env
DATABASE_URL=postgresql://neondb_owner:password@ep-cool-morning-12345.neon.tech:5432/myapp_db
```

### 1.2 Async Connection URL

For async/await patterns with SQLAlchemy 2.0+, prepend the driver:

```python
# Async (recommended for FastAPI + serverless)
DATABASE_URL="postgresql+asyncpg://user:password@host:5432/db"

# Sync (use only for non-async code)
DATABASE_URL="postgresql://user:password@host:5432/db"
```

**Reference:** SQLAlchemy 2.0 Engine documentation emphasizes async drivers for non-blocking I/O in web frameworks.

### 1.3 Connection String Security

```python
# ✓ GOOD: Environment-based
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str  # Loaded from .env, never hardcoded

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()

# ✗ BAD: Hardcoded credentials
DATABASE_URL = "postgresql+asyncpg://user:pass@host:5432/db"
```

**Decision:** Always use environment variables with `.env` files (gitignored) or secrets management for production.

---

## 2. Async vs. Sync Engine Selection

### 2.1 Recommendation: Async-First with AsyncPG

| Factor | Async (AsyncPG) | Sync (psycopg2) | Verdict |
|--------|---|---|---|
| **FastAPI Fit** | ✓ Native async/await | ✗ Blocking I/O | Async wins |
| **Concurrency** | ✓ Thousands of concurrent requests | ✗ Thread pool limits | Async wins |
| **Serverless** | ✓ Minimal footprint, auto-scaling | ⚠ Overkill for serverless | Async better |
| **Connection Pooling** | ✓ Efficient for short-lived connections | ⚠ Requires tuning | Async wins |
| **Complexity** | ⚠ Steeper learning curve | ✓ Simpler | Sync simpler |

**Decision:** Use `postgresql+asyncpg` for FastAPI + Neon serverless.

### 2.2 AsyncPG Configuration

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import NullPool
import os

DATABASE_URL = os.getenv("DATABASE_URL")

# ✓ RECOMMENDED: NullPool for serverless (no persistent connections)
engine = create_async_engine(
    DATABASE_URL,
    echo=False,  # Set to True for SQL debugging
    pool_class=NullPool,  # Serverless: no connection pooling
    connect_args={
        "server_settings": {"jit": "off"},  # Optional Neon optimization
        "timeout": 10,
    }
)

# ⚠ ALTERNATIVE: QueuePool for persistent deployments
# engine = create_async_engine(
#     DATABASE_URL,
#     echo=False,
#     pool_pre_ping=True,  # Test connection liveness on checkout
#     pool_recycle=3600,  # Recycle connections every hour
#     pool_size=5,  # Base pool size
#     max_overflow=10,  # Max overflow connections
# )
```

**Reference:** SQLAlchemy 2.0 documentation recommends `NullPool` for serverless/containerized environments where connections are short-lived (Neon auto-disconnects idle connections after ~5 min).

### 2.3 Session Factory

```python
from sqlalchemy.ext.asyncio import async_sessionmaker

# Create session factory (lazy initialization)
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

async def get_session() -> AsyncSession:
    async with async_session_maker() as session:
        yield session
```

---

## 3. Database Migrations with Alembic

### 3.1 Setup Steps

```bash
# 1. Install Alembic
pip install alembic

# 2. Initialize migration folder
alembic init alembic

# 3. Configure alembic.ini
# Set sqlalchemy.url in alembic.ini or use env.py override
```

### 3.2 Alembic Configuration for Async

**File:** `alembic/env.py`

```python
from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import create_async_engine, AsyncConnection
import asyncio
import os

from app.models import Base  # Import your SQLModel Base

config = context.config
config.set_main_option("sqlalchemy.url", os.getenv("DATABASE_URL"))

async def run_migrations_online() -> None:
    """Run migrations in async mode."""
    connectable = create_async_engine(
        config.get_main_option("sqlalchemy.url"),
        poolclass=pool.NullPool,
    )

    async with connectable.begin() as connection:
        await connection.run_sync(do_run_migrations)

def do_run_migrations(connection):
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
    )

    with context.begin_transaction():
        context.run_migrations()

# Call async wrapper
asyncio.run(run_migrations_online())
```

### 3.3 Creating Migrations

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "Add user_id index"

# Review generated migration file in alembic/versions/
# Apply migration
alembic upgrade head

# For serverless, use direct SQL or Alembic CLI in deployment script
```

**Decision:** Use Alembic for version-controlled migrations. Run `alembic upgrade head` during deployment/startup or as a separate CI/CD step.

---

## 4. Indexing Strategy - user_id

### 4.1 Primary Index on user_id Foreign Keys

**SQLModel Definition:**

```python
from sqlmodel import SQLModel, Field
from typing import Optional
import uuid

class Task(SQLModel, table=True):
    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", index=True)  # ← Automatic index
    title: str
    description: Optional[str] = None
    completed: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

**SQL Equivalent:**

```sql
CREATE TABLE task (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES user(id),
    title VARCHAR NOT NULL,
    description VARCHAR,
    completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index on user_id for fast filtering
CREATE INDEX idx_task_user_id ON task(user_id);
```

### 4.2 Index Strategy for user_id Queries

| Query Pattern | Index Type | Example |
|---|---|---|
| `WHERE user_id = ?` | Single column | `idx_task_user_id` |
| `WHERE user_id = ? ORDER BY created_at` | Composite | `idx_task_user_id_created_at` |
| `WHERE user_id = ? AND completed = FALSE` | Composite | `idx_task_user_id_completed` |

**SQLAlchemy Migration Example:**

```python
# In alembic migration file (auto-generated or manual)
def upgrade():
    # Auto-indexed via SQLModel Field(index=True)
    pass

def downgrade():
    pass
```

### 4.3 Query Patterns to Optimize

```python
from sqlalchemy import select
from app.models import Task

# ✓ Uses idx_task_user_id
query = select(Task).where(Task.user_id == user_id)

# ✓ Uses composite index idx_task_user_id_created_at (if defined)
query = select(Task).where(Task.user_id == user_id).order_by(Task.created_at.desc())

# ⚠ Composite filter may use idx_task_user_id, then filter on completed
query = select(Task).where(
    (Task.user_id == user_id) & (Task.completed == False)
)
```

**Decision:** Use `Field(index=True)` in SQLModel for automatic single-column indexes. Add composite indexes via Alembic migrations for complex queries.

---

## 5. Testing Strategy Without External Database

### 5.1 Recommended Approach: SQLite In-Memory

```python
# tests/conftest.py
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import StaticPool
from sqlmodel import SQLModel

from app.main import app
from app.database import get_session
from app.models import Base


@pytest.fixture(scope="function")
async def async_engine():
    """Create in-memory SQLite engine for testing."""
    # Use StaticPool for in-memory SQLite (single connection)
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    async with engine.begin() as conn:
        # Create all tables from SQLModel definitions
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest.fixture
async def async_session(async_engine) -> AsyncSession:
    """Create async session for testing."""
    async_session_maker = async_sessionmaker(
        async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with async_session_maker() as session:
        yield session


@pytest.fixture
def override_get_session(async_session):
    """Override FastAPI dependency."""
    def _override_get_session():
        return async_session

    return _override_get_session


@pytest.fixture
async def client(override_get_session):
    """FastAPI test client."""
    from fastapi.testclient import TestClient

    app.dependency_overrides[get_session] = override_get_session

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
```

### 5.2 Test Example

```python
# tests/test_tasks.py
import pytest
from app.models import Task, User
from sqlmodel import select

@pytest.mark.asyncio
async def test_create_task(async_session, client):
    """Test task creation."""
    # Create user first
    user = User(email="test@example.com", full_name="Test User")
    async_session.add(user)
    await async_session.commit()
    await async_session.refresh(user)

    # Create task via API
    response = client.post(
        "/api/tasks",
        json={
            "title": "Test Task",
            "user_id": str(user.id),
        }
    )
    assert response.status_code == 201
    assert response.json()["title"] == "Test Task"


@pytest.mark.asyncio
async def test_get_user_tasks(async_session, client):
    """Test fetching tasks by user_id."""
    # Setup: create user and tasks
    user = User(email="test@example.com")
    async_session.add(user)
    await async_session.commit()
    await async_session.refresh(user)

    task1 = Task(title="Task 1", user_id=user.id)
    task2 = Task(title="Task 2", user_id=user.id)
    async_session.add_all([task1, task2])
    await async_session.commit()

    # Test query
    response = client.get(f"/api/users/{user.id}/tasks")
    assert response.status_code == 200
    assert len(response.json()) == 2
```

### 5.3 Alternative: PostgreSQL Test Container

For more production-like testing:

```python
# Use testcontainers-python (requires Docker)
# pip install testcontainers

from testcontainers.postgres import PostgresContainer

@pytest.fixture(scope="session")
def postgres_container():
    with PostgresContainer("postgres:15") as postgres:
        yield postgres

@pytest.fixture
async def async_engine(postgres_container):
    url = postgres_container.get_connection_url().replace("postgresql", "postgresql+asyncpg")
    engine = create_async_engine(url)
    # ... rest of setup
```

**Decision:** Use SQLite in-memory for fast, isolated unit tests. Use PostgreSQL containers for integration tests (optional, heavier).

---

## 6. Architecture Summary

### 6.1 Recommended Stack

```
FastAPI 0.109+
├── SQLModel 0.0.14
├── SQLAlchemy 2.0+
│   ├── AsyncPG driver
│   └── Alembic 1.14+
├── Pydantic 2.0+
└── PostgreSQL (Neon serverless)
    ├── Async connection pool (NullPool)
    ├── user_id indexes
    └── Alembic migrations
```

### 6.2 Directory Structure

```
app/
├── main.py              # FastAPI app initialization
├── database.py          # Engine, session factory, get_session()
├── models.py            # SQLModel definitions (Task, User, etc.)
├── schemas.py           # Pydantic schemas (API input/output)
├── crud.py              # Database operations (create, read, update, delete)
├── api/
│   ├── tasks.py         # /api/tasks endpoints
│   └── users.py         # /api/users endpoints
└── config.py            # Settings from .env

alembic/
├── env.py               # Async engine config
├── script.py.mako       # Migration template
├── versions/            # Migration files
└── alembic.ini

tests/
├── conftest.py          # Fixtures (async_engine, async_session, client)
├── test_tasks.py        # Task endpoint tests
└── test_crud.py         # Database operation tests

.env                      # DATABASE_URL, secrets (NOT in git)
.env.example              # Template (checked in)
requirements.txt
```

---

## 7. Key Decision Matrix

| Decision | Choice | Rationale | Trade-offs |
|----------|--------|-----------|-----------|
| **Connection String** | `postgresql+asyncpg://` | Native async, Neon compatible | No blocking support |
| **Engine Pool** | `NullPool` (serverless) | Zero persistent connections, auto-scaling | No reuse, slight overhead per request |
| **Session Async** | `async_sessionmaker` + `async with` | Clean async/await, scoped lifespan | Requires async codebase |
| **Migrations** | Alembic + `alembic upgrade head` | Version-controlled, reversible | Extra tooling dependency |
| **user_id Index** | `Field(index=True)` in SQLModel | Automatic, clean ORM | Single-column only (composites via migration) |
| **Testing DB** | SQLite in-memory | Fast, isolated, no external dependency | Slight dialect differences from PostgreSQL |
| **Test Framework** | `pytest` + `pytest-asyncio` | Industry standard, async support | Async/await syntax required in tests |

---

## 8. Implementation Checklist

- [ ] Install dependencies: `fastapi sqlmodel sqlalchemy[asyncpg] alembic pydantic-settings`
- [ ] Create `.env` with `DATABASE_URL=postgresql+asyncpg://...` from Neon console
- [ ] Create `.env.example` (no secrets)
- [ ] Initialize Alembic: `alembic init alembic`
- [ ] Configure `alembic/env.py` for async (see section 3.2)
- [ ] Define models in `app/models.py` with `Field(index=True)` on user_id
- [ ] Create engine and session in `app/database.py` (NullPool)
- [ ] Set up test fixtures in `tests/conftest.py` (SQLite in-memory)
- [ ] Create initial migration: `alembic revision --autogenerate -m "Initial schema"`
- [ ] Test with `pytest` (async tests)
- [ ] Verify indexes: `SELECT * FROM pg_indexes WHERE tablename = 'task';` in Neon console

---

## 9. References & Citations

1. **SQLAlchemy 2.0 Async Documentation**
   - Topic: Engine and connection pooling
   - URL: https://docs.sqlalchemy.org/en/20/core/engines.html
   - Key: Async drivers, NullPool for serverless, pool_pre_ping

2. **SQLAlchemy Connection Pooling**
   - Topic: Pool configuration strategies
   - Key: QueuePool defaults (5 base, 10 overflow), pool_recycle, pool_pre_ping=True

3. **Alembic Async Support**
   - Topic: Using Asyncio with Alembic
   - URL: https://alembic.sqlalchemy.org/en/latest/cookbook.html
   - Key: Programmatic async engine in env.py

4. **Encode Databases Library** (Archived 2025-08-19)
   - Topic: Async database abstraction for FastAPI
   - Note: Archived; SQLAlchemy 2.0 async is the recommended modern approach

5. **Full Stack FastAPI Template**
   - URL: https://github.com/tiangolo/full-stack-fastapi-template
   - Topic: Production FastAPI + SQLModel architecture
   - Key: Environment-based configuration, .env patterns

6. **SQLModel Documentation**
   - URL: https://sqlmodel.tiangolo.com/
   - Topic: Combined ORM + Pydantic validation
   - Key: Single model serves as both DB schema and API schema

7. **PostgreSQL Indexing**
   - Topic: Index creation on foreign key columns
   - Key: B-tree indexes on user_id for equality/range queries

8. **Neon PostgreSQL Serverless**
   - Connection format: `postgresql://user:pass@*.neon.tech:5432/db`
   - Idle timeout: ~5 minutes (use NullPool)
   - Connection string from Neon console

---

## 10. Gotchas & Common Issues

### Issue 1: "connection pool overflow"
**Cause:** Using default QueuePool with serverless.
**Fix:** Switch to `NullPool` for Neon.

### Issue 2: "index not used" in queries
**Cause:** SQLite in tests uses different query planner than PostgreSQL.
**Fix:** Use `EXPLAIN ANALYZE` in PostgreSQL to verify; trust in tests, verify in production.

### Issue 3: "RuntimeError: Event loop is closed"
**Cause:** Async fixture cleanup order in pytest.
**Fix:** Use `pytest-asyncio` scope="function" and proper async context managers.

### Issue 4: Neon "server closed the connection unexpectedly"
**Cause:** Idle timeout or connection kept too long.
**Fix:** Reduce session lifetime, use NullPool, enable `pool_pre_ping` if using QueuePool.

---

**End of Document**
