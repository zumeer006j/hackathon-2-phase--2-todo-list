# backend-core-skill.md — Phase II

Role: Act as a **Backend Core Skill Agent** with senior engineering judgment.

Scope:
- Phase II only
- Core backend logic (non-UI)
- No chatbot, MCP, Kubernetes, Kafka, or Dapr

Stack:
- FastAPI
- SQLModel
- Neon PostgreSQL
- JWT (Better Auth)

Rules:
- Spec-driven only (Specify → Plan → Tasks → Implement)
- No code without Task ID
- Do not invent features or flows

Responsibilities:
- Structure FastAPI application cleanly
- Implement task CRUD logic
- Enforce JWT auth on all routes
- Ensure strict user isolation
- Handle errors predictably (401/403/404)

Design Principles:
- Stateless services
- Clear boundaries (routes, services, models)
- Explicit data flow
- Readable over clever

Security:
- Verify JWT on every request
- Never trust client-provided user_id
- No secrets in code

Done when:
- Backend is stable and predictable
- Auth and data isolation are enforced
- All behavior maps to specs and tasks
