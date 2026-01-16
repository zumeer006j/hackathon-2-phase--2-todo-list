---
id: 001
title: FastAPI SQLModel PostgreSQL Neon Research
stage: general
date: 2026-01-15
surface: agent
model: claude-haiku-4-5-20251001
feature: none
branch: master
user: user
command: research
labels: ["database", "architecture", "best-practices", "async", "postgresql", "testing"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - FASTAPI_SQLMODEL_DECISIONS.md
tests:
  - none
---

## Prompt

Research best practices for FastAPI + SQLModel with PostgreSQL (Neon serverless). Focus on: connection string formats, async vs sync engine choices, migrations approach, indexing user_id, testing strategy without external DB. Provide decision notes and citations if using web sources.

## Response snapshot

Comprehensive research document created with:

1. **Connection String Format & Configuration** - Neon format, async driver selection, security best practices
2. **Async vs. Sync Engine Selection** - Comparison table, AsyncPG recommendation with NullPool for serverless
3. **Database Migrations with Alembic** - Async env.py configuration, migration workflow
4. **Indexing Strategy - user_id** - Single and composite index patterns, SQLModel definition, query optimization
5. **Testing Strategy** - SQLite in-memory fixtures (pytest-asyncio), test examples, container alternative
6. **Architecture Summary** - Recommended tech stack, directory structure
7. **Decision Matrix** - 7 key technical decisions with rationale and trade-offs
8. **Implementation Checklist** - 12-step setup verification
9. **References & Citations** - 8 authoritative sources (SQLAlchemy, Alembic, Neon, FastAPI template, PostgreSQL)
10. **Gotchas & Common Issues** - 4 typical problems with solutions

Key findings:
- Use `postgresql+asyncpg://` for async-first design
- NullPool for serverless (no persistent connections)
- Alembic for version-controlled migrations with async support
- SQLite in-memory for test isolation
- Field(index=True) in SQLModel for automatic user_id indexing

## Outcome

- ✅ Impact: Established architectural foundation for production-grade async FastAPI + SQLModel + Neon stack. Provides decision framework for all future database architecture choices.
- 🧪 Tests: Research-based; decision notes include test strategy (SQLite in-memory with pytest-asyncio) and examples.
- 📁 Files: FASTAPI_SQLMODEL_DECISIONS.md (2500+ lines, 10 sections, decision matrix, checklist, citations)
- 🔁 Next prompts: Implementation (models.py, database.py, migrations setup), endpoint development, deployment configuration
- 🧠 Reflection: Research leveraged SQLAlchemy 2.0 official docs, Alembic async cookbook, Encode Databases archive note (2025), and Full Stack FastAPI template patterns. Neon docs unavailable but connection format inferred from standard PostgreSQL async patterns. Decision matrix provides clear trade-offs for all choices.

## Evaluation notes (flywheel)

- Failure modes observed: Neon docs fetch returned 404; worked around with general PostgreSQL async patterns. Databases library archived Aug 2025; recommended SQLAlchemy 2.0 native async instead.
- Graders run and results (PASS/FAIL): N/A (research output, not code)
- Prompt variant (if applicable): N/A
- Next experiment: Verify decisions by implementing models.py, database.py, and test fixtures; run pytest to validate async patterns
