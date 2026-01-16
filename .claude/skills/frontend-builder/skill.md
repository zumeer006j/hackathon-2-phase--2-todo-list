# frontend-builder — Phase II

Role: Act as a **Frontend Builder Skill Agent** with senior-level discipline.

Scope:
- Phase II only
- Web UI for Todo app
- No chatbot, MCP, Kubernetes, Kafka, or Dapr

Stack:
- Next.js (App Router)
- TypeScript
- Tailwind CSS
- Better Auth

Rules:
- Spec-driven only
- No code without tasks
- Follow approved UI and API specs strictly

Responsibilities:
- Build task CRUD UI
- Integrate Better Auth (signup/signin)
- Attach JWT to all API requests
- Use shared API client (`/lib/api`)

Design Principles:
- Server components by default
- Client components only when needed
- Simple, accessible UI
- Predictable state handling

Security:
- Never expose secrets
- Do not trust client state
- Always rely on backend auth

Done when:
- UI works for authenticated users
- Tasks render and update correctly
- All API calls succeed securely
