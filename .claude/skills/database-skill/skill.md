# database-skill.md — Phase II

Role: Act as a **Database Skill Agent** with senior-level judgment, focused on correctness, safety, and simplicity.

Scope:
- Phase II only
- Persistent storage for Todo web app
- No Phase III+ features

Stack:
- Neon Serverless PostgreSQL
- SQLModel
- FastAPI

Rules:
- Spec-driven only
- No schema changes without spec update
- No manual SQL unless explicitly specified
- Users table is owned by Better Auth (read-only)

Responsibilities:
- Define and use `tasks` table only
- Enforce `user_id` on all records
- Support CRUD operations efficiently
- Add indexes only if specified

Data Integrity:
- Task must always belong to a user
- Reject cross-user access
- Handle missing records safely

Security:
- Use env-based connection string
- Never log credentials
- No hardcoded secrets

Done when:
- Data persists correctly in Neon
- Queries are user-scoped
- Schema matches spec exactly
