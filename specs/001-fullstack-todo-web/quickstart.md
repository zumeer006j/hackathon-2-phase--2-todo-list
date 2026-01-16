# Quickstart: Full-Stack Multi-User Todo Web App

## Prerequisites

- Python (3.11+)
- Node.js (18+ recommended)

## Setup

1. Copy environment templates and fill values:

- Copy `.env.example` to `.env`
- Copy `backend/.env.example` to `backend/.env`
- Copy `frontend/.env.example` to `frontend/.env.local`

2. Backend (FastAPI)

- Create venv: `python -m venv backend/.venv`
- Activate venv
- Install deps: `pip install -r backend/requirements.txt`
- Run API: `uvicorn app.main:app --reload --app-dir backend/src`

3. Frontend (Next.js)

- Install deps: `npm install`
- Run dev server: `npm run dev`

## Manual Verification Checklist

### US1: Sign in and see my task list

- Sign in as User A → confirm you reach task list
- Create tasks as User A
- Sign in as User B → confirm you do not see User A’s tasks
- Without auth token: confirm task endpoints return 401

### US2: Create, edit, delete tasks

- Create a task → it appears
- Edit task title/description → changes persist after refresh
- Delete task → it disappears after refresh

### US3: Toggle completion

- Toggle complete on a task → UI updates
- Refresh → completion state persists
- Toggle back → state persists
