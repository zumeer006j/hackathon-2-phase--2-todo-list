from sqlmodel import SQLModel

from app.db.session import engine
from app.models.task import Task  # noqa: F401


async def init_db() -> None:
    # Import models above so SQLModel metadata includes them.
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
