---
description: "Implementation task list"
---

# Tasks: Full-Stack Multi-User Todo Web App

**Feature**: `001-fullstack-todo-web`
**Input**: `specs/001-fullstack-todo-web/spec.md`, `specs/001-fullstack-todo-web/research.md` (plan.md exists but is currently a template placeholder)

**Tests**: Not explicitly requested in the feature spec → tasks below focus on implementation + manual verification checkpoints.

## Assumptions for task execution (until plan.md is finalized)

- Monorepo root contains two top-level projects:
  - `backend/` (FastAPI + SQLModel)
  - `frontend/` (Next.js App Router)
- Backend exposes REST endpoints under `/api/...`.
- JWT is provided by Better Auth on the frontend and sent to the backend as `Authorization: Bearer <token>`.
- Backend verifies JWT using `BETTER_AUTH_SECRET` and enforces user isolation.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish repo structure and baseline configuration for both apps.

- [x] T001 Create monorepo web structure in backend/ and frontend/
- [x] T002 [P] Initialize FastAPI project skeleton in backend/ (backend/pyproject.toml, backend/src/app/main.py)
- [x] T003 [P] Initialize Next.js App Router project in frontend/ (frontend/package.json, frontend/app/layout.tsx)
- [x] T004 [P] Add environment templates in .env.example and per-app examples (backend/.env.example, frontend/.env.example)
- [x] T005 Add root-level scripts documentation for running apps locally in specs/001-fullstack-todo-web/quickstart.md

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented.

- [x] T006 Create backend settings loader in backend/src/app/core/config.py (DATABASE_URL, BETTER_AUTH_SECRET, CORS_ORIGINS)
- [x] T007 Create backend DB session/engine module in backend/src/app/db/session.py (SQLModel engine + session dependency)
- [x] T008 Define Task persistence model in backend/src/app/models/task.py (id, user_id, title, description, completed, created_at, updated_at)
- [x] T009 Add database initialization/migration approach in backend/src/app/db/init_db.py (create schema for dev)
- [x] T010 Implement JWT verification utility in backend/src/app/auth/jwt.py (verify signature, exp; extract user_id from sub)
- [x] T011 Implement FastAPI auth dependency in backend/src/app/auth/deps.py (require token; deny if path user_id != token user_id)
- [x] T012 Create backend API router structure in backend/src/app/api/router.py and mount in backend/src/app/main.py
- [x] T013 [P] Add health endpoint in backend/src/app/api/routes/health.py
- [x] T014 Add consistent error responses in backend/src/app/api/errors.py (401 for auth failure, 403 for forbidden)
- [x] T015 Add CORS middleware configuration in backend/src/app/main.py

**Checkpoint**: Backend can start, connect to DB, and reject unauthorized requests.

---

## Phase 3: User Story 1 - Sign in and see my task list (Priority: P1) 🎯 MVP

**Goal**: A signed-in user can access the app and view only their own task list.

**Independent Test**: Sign in as User A and User B; each sees only their own tasks; requests without JWT are blocked.

### Implementation for User Story 1

- [ ] T016 [P] [US1] Configure Better Auth client in frontend/lib/auth.ts
- [ ] T017 [P] [US1] Create sign-in UI in frontend/app/__auth/signin/page.tsx
- [ ] T018 [P] [US1] Create sign-up UI in frontend/app/__auth/signup/page.tsx
- [ ] T019 [US1] Create frontend auth/session helper in frontend/lib/session.ts (retrieve current JWT/session)
- [x] T020 [P] [US1] Implement GET task list endpoint in backend/src/app/api/routes/tasks.py (GET /api/{user_id}/tasks)
- [ ] T021 [US1] Implement frontend API client wrapper in frontend/lib/api.ts (attach Authorization header)
- [ ] T022 [US1] Implement tasks list page in frontend/app/tasks/page.tsx (fetch + render)
- [ ] T023 [US1] Add route protection (redirect to sign-in when unauthenticated) in frontend/middleware.ts

**Checkpoint**: User Story 1 is fully functional and demoable.

---

## Phase 4: User Story 2 - Create, edit, and delete tasks (Priority: P2)

**Goal**: A signed-in user can create tasks, edit tasks, and delete tasks.

**Independent Test**: Create a task, confirm it appears, update it, refresh and confirm persisted, then delete it.

### Implementation for User Story 2

- [ ] T024 [P] [US2] Define request/response schemas in backend/src/app/schemas/task.py (create/update/read)
- [ ] T025 [P] [US2] Implement task service layer in backend/src/app/services/tasks.py (CRUD scoped by user_id)
- [ ] T026 [P] [US2] Implement create task endpoint in backend/src/app/api/routes/tasks.py (POST /api/{user_id}/tasks)
- [ ] T027 [P] [US2] Implement get task endpoint in backend/src/app/api/routes/tasks.py (GET /api/{user_id}/tasks/{id})
- [ ] T028 [P] [US2] Implement update task endpoint in backend/src/app/api/routes/tasks.py (PUT /api/{user_id}/tasks/{id})
- [ ] T029 [P] [US2] Implement delete task endpoint in backend/src/app/api/routes/tasks.py (DELETE /api/{user_id}/tasks/{id})
- [ ] T030 [US2] Extend frontend API client in frontend/lib/api.ts (createTask, updateTask, deleteTask)
- [ ] T031 [P] [US2] Add task form component in frontend/components/TaskForm.tsx (create/edit)
- [ ] T032 [US2] Wire create flow into frontend/app/tasks/page.tsx (create + refresh list)
- [ ] T033 [US2] Wire edit flow into frontend/app/tasks/page.tsx (edit + refresh list)
- [ ] T034 [US2] Wire delete flow into frontend/app/tasks/page.tsx (delete + refresh list)

**Checkpoint**: User Story 2 works end-to-end for a signed-in user.

---

## Phase 5: User Story 3 - Mark tasks complete / incomplete (Priority: P3)

**Goal**: A signed-in user can toggle completion status on a task.

**Independent Test**: Toggle a task complete/incomplete and confirm the state persists after refresh.

### Implementation for User Story 3

- [ ] T035 [P] [US3] Implement toggle completion endpoint in backend/src/app/api/routes/tasks.py (PATCH /api/{user_id}/tasks/{id}/complete)
- [ ] T036 [US3] Extend frontend API client in frontend/lib/api.ts (toggleComplete)
- [ ] T037 [P] [US3] Add task item component in frontend/components/TaskItem.tsx (checkbox + visual state)
- [ ] T038 [US3] Integrate toggle UI into frontend/app/tasks/page.tsx

**Checkpoint**: User Story 3 works end-to-end.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Hardening, UX, and consistency across all stories.

- [ ] T039 Add validation rules for tasks in backend/src/app/schemas/task.py (title required; reasonable length limits)
- [ ] T040 Add frontend validation UX in frontend/components/TaskForm.tsx (required title; error messaging)
- [ ] T041 Ensure backend authorization errors do not leak existence in backend/src/app/api/errors.py (consistent 403 for forbidden access)
- [ ] T042 Add frontend 401/403 handling in frontend/lib/api.ts (redirect to sign-in on 401; show generic error on 403)
- [ ] T043 Add basic responsive styling in frontend/app/globals.css and frontend/app/tasks/page.tsx
- [ ] T044 Add DB index for user_id via model index or migration note in backend/src/app/models/task.py
- [ ] T045 Manual end-to-end verification checklist in specs/001-fullstack-todo-web/quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- Phase 1 (Setup) → blocks Phase 2
- Phase 2 (Foundational) → blocks all user stories
- Phase 3 (US1) → blocks Phase 4/5 frontend work (US2/US3 require auth + list UI); backend endpoints can be implemented once Phase 2 is done
- Phase 6 (Polish) → after core stories

### User Story Dependencies

- **US1 (P1)**: Depends on Phase 2.
- **US2 (P2)**: Depends on US1 for authenticated UX and list page integration.
- **US3 (P3)**: Depends on US1 for authenticated UX and list page integration.

---

## Parallel Execution Examples

### Phase 1 (Setup)

These can be done in parallel:
- T002 (backend skeleton) || T003 (frontend skeleton) || T004 (env templates)

### User Story 1

These can be done in parallel:
- T016 (auth config) || T017 (sign-in UI) || T018 (sign-up UI) || T020 (backend list endpoint)

### User Story 2

These can be done in parallel:
- T024 (schemas) || T025 (service layer) || T026–T029 (endpoints) || T031 (TaskForm component)

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 and Phase 2
2. Complete US1 (Phase 3)
3. Validate US1 independent test, then proceed

### Incremental Delivery

- Add US2 (Phase 4), validate
- Add US3 (Phase 5), validate
- Apply cross-cutting polish (Phase 6)
