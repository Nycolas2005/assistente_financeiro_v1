from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.session import get_db_session


async def database_session() -> AsyncGenerator[AsyncSession, None]:
    async for session in get_db_session():
        yield session
