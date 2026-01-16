---
id: 001
title: Create Phase II spec
stage: spec
date: 2026-01-15
surface: agent
model: claude-sonnet-4-5-20250929
feature: 001-fullstack-todo-web
branch: 001-fullstack-todo-web
user: cz
command: /sp.specify
labels: ["spec","phase-ii","todo","auth","multi-user"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - specs/001-fullstack-todo-web/spec.md
  - specs/001-fullstack-todo-web/checklists/requirements.md
tests:
  - none
---

## Prompt

## Phase II — Full-Stack Web Application

**Project:** Hackathon Todo (Console → Web)

---

## Target Audience
- Hackathon participants using Claude Code + Spec-Kit Plus
- Basic Python, JavaScript, REST API knowledge

---

## Objective
- Convert a console todo app into a multi-user full-stack web app
- Use spec-driven workflow only (no manual coding)

---

## Scope
- Implement all Basic Level features as a web app
- Frontend: Next.js 16+ (App Router)
- Backend: FastAPI + SQLModel
- Database: Neon Serverless PostgreSQL
- Auth: Better Auth (JWT-based)

---

## Success Criteria
- Task CRUD + completion works end-to-end
- Authenticated users see only their own tasks
- JWT required on all API requests
- Data persists in Neon DB
- Responsive UI (desktop + mobile)

---

## Constraints
- No manual coding
- Monorepo required
- Fixed tech stack
- JWT auth mandatory

---

## Not Building
- Chatbot (Phase III)
- AI features
- Real-time collaboration
- Mobile apps

---

## API Endpoints

| Method | Endpoint | Description |
|------|---------|-------------|
| GET | `/api/{user_id}/tasks` | List tasks |
| POST | `/api/{user_id}/tasks` | Create task |
| GET | `/api/{user_id}/tasks/{id}` | Get task |
| PUT | `/api/{user_id}/tasks/{id}` | Update task |
| DELETE | `/api/{user_id}/tasks/{id}` | Delete task |
| PATCH | `/api/{user_id}/tasks/{id}/complete` | Toggle complete |

---

## Auth & Security
- JWT issued by Better Auth
- Token required on all requests
- Backend verifies JWT using `BETTER_AUTH_SECRET`
- User ID in token must match route user ID

---

## Database
- `users` (managed by Better Auth)
- `tasks`:
  - id, user_id, title, description, completed, timestamps
- Index on `tasks.user_id`

---

## Completion Criteria
- All endpoints secured
- UI + API integrated
- Data persists
- Ready for Phase III

---

## Response snapshot

- Created a new feature branch and spec directory for Phase II.
- Wrote a technology-agnostic specification describing user scenarios, functional requirements, key entities, edge cases, and measurable success criteria for a multi-user todo web app.
- Created a spec quality checklist and updated it based on a validation pass.

## Outcome

- ✅ Impact: Feature spec + quality checklist ready for the next workflow step.
- 🧪 Tests: none
- 📁 Files: Updated spec.md and added a requirements checklist.
- 🔁 Next prompts: Run /sp.clarify (optional) or /sp.plan to proceed.
- 🧠 Reflection: Keep future specs free of implementation detail while ensuring requirements stay testable.

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): not run
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): Add explicit acceptance criteria per requirement during /sp.clarify if needed.
