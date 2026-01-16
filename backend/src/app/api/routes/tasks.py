from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.auth.deps import get_current_user_id, require_matching_path_user_id
from app.db.session import get_session
from app.models.task import Task

router = APIRouter(prefix="/api", tags=["tasks"])


@router.get("/{user_id}/tasks", response_model=list[Task])
async def list_tasks(
    user_id: str,
    token_user_id: str = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_session),
) -> list[Task]:
    require_matching_path_user_id(user_id, token_user_id)

    result = await session.execute(select(Task).where(Task.user_id == token_user_id))
    return list(result.scalars().all())
