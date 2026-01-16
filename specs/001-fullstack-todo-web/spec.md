# Feature Specification: Full-Stack Multi-User Todo Web App

**Feature Branch**: `001-fullstack-todo-web`
**Created**: 2026-01-15
**Status**: Draft
**Input**: User description: "## Phase II — Full-Stack Web Application (Hackathon Todo: Console → Web). Build a multi-user web version with task CRUD + completion, JWT-required requests, and per-user task isolation."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Sign in and see my task list (Priority: P1)

As a signed-in user, I want to access the application and immediately see my own task list so I can continue managing my work.

**Why this priority**: Without sign-in and a user-scoped task list, the app cannot be multi-user.

**Independent Test**: Can be fully tested by signing in as User A, creating tasks, signing in as User B, and confirming each user only sees their own tasks.

**Acceptance Scenarios**:

1. **Given** a user account exists, **When** the user signs in successfully, **Then** the user is taken to their task list.
2. **Given** two different signed-in users, **When** each user views the task list, **Then** each user sees only tasks that belong to them.

---

### User Story 2 - Create, edit, and delete tasks (Priority: P2)

As a signed-in user, I want to create tasks and update or delete them so I can keep my list accurate.

**Why this priority**: Task CRUD is the core value of a todo application.

**Independent Test**: Can be tested by creating a task, verifying it appears in the list, updating its fields, and deleting it.

**Acceptance Scenarios**:

1. **Given** a signed-in user on their task list, **When** they create a task with a title, **Then** the new task appears in their list.
2. **Given** an existing task owned by the signed-in user, **When** they edit the task, **Then** the task changes are saved and reflected in the list.
3. **Given** an existing task owned by the signed-in user, **When** they delete the task, **Then** the task no longer appears in their list.

---

### User Story 3 - Mark tasks complete / incomplete (Priority: P3)

As a signed-in user, I want to mark tasks complete or incomplete so I can track what I've finished.

**Why this priority**: Completion state is a basic todo workflow that users expect.

**Independent Test**: Can be tested by toggling a task to completed and back, verifying the state persists when reloading.

**Acceptance Scenarios**:

1. **Given** an incomplete task owned by the signed-in user, **When** the user marks it complete, **Then** the task is shown as completed.
2. **Given** a completed task owned by the signed-in user, **When** the user marks it incomplete, **Then** the task is shown as not completed.

---

### Edge Cases

- What happens when a request is made without valid authentication?
- What happens when a signed-in user tries to access another user’s task (list, view, update, delete, toggle complete)?
- What happens when a user submits an invalid task payload (e.g., missing title or title too long)?
- What happens when a task ID does not exist or does not belong to the signed-in user?

## Requirements *(mandatory)*

### Assumptions

- Users are required to sign in before interacting with tasks.
- Tasks have at least a title and an optional description.
- Tasks are private by default and are never shared across users.

### Dependencies

- An identity provider issues signed authentication tokens for users.
- A persistent data store is available to save and retrieve user-owned tasks.

### Functional Requirements

- **FR-001**: The system MUST allow a person to sign up for a user account.
- **FR-002**: The system MUST allow a user to sign in and sign out.
- **FR-003**: The system MUST require valid authentication for all task-related operations.
- **FR-004**: The system MUST ensure that a user can view only their own tasks.
- **FR-005**: The system MUST allow a signed-in user to create a task with, at minimum, a title.
- **FR-006**: The system MUST allow a signed-in user to list all of their tasks.
- **FR-007**: The system MUST allow a signed-in user to view a single task that they own.
- **FR-008**: The system MUST allow a signed-in user to update a task that they own.
- **FR-009**: The system MUST allow a signed-in user to delete a task that they own.
- **FR-010**: The system MUST allow a signed-in user to mark a task they own as complete and to mark it as incomplete.
- **FR-011**: When authentication is missing or invalid, the system MUST deny access and present a user-understandable error.
- **FR-012**: When a user attempts to access a task they do not own, the system MUST deny access and MUST NOT disclose whether the task exists.
- **FR-013**: The system MUST persist each user’s tasks so they remain available after the user signs out and returns later.
- **FR-014**: The system MUST support use on both desktop and mobile screen sizes.

### Key Entities *(include if feature involves data)*

- **User**: A person with an account who can sign in and manage their own tasks.
- **Task**: A user-owned item representing something to do; includes a title, optional description, completion state, and timestamps for creation/update.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A signed-in user can create a new task and see it appear in their task list immediately.
- **SC-002**: A signed-in user can update a task and observe the updated values after refreshing the page.
- **SC-003**: A signed-in user can delete a task and confirm it no longer appears after refreshing the page.
- **SC-004**: Given two different signed-in users, each user sees only their own tasks across all task views.
- **SC-005**: When a signed-out user attempts a task action, the system consistently blocks the action.
- **SC-006**: For a typical interactive user, each core task action (view list, create, update, delete, toggle completion) completes in under 2 seconds, measured from the user’s action to the updated UI being visible.
