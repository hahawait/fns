from typing import AsyncIterable

from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from config import Config, get_config
from infra.db.postgresql.database import session_maker



class BaseProvider(Provider):
    @provide(scope=Scope.APP)
    def config(self) -> Config:
        return get_config()

    @provide(scope=Scope.APP)
    def session_pool(self, config: Config) -> async_sessionmaker:
        return session_maker(config)

    @provide(scope=Scope.REQUEST)
    async def get_session(
        self, session_pool: async_sessionmaker
    ) -> AsyncIterable[AsyncSession]:
        async with session_pool() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
