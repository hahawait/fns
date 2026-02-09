from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from config import Config


def session_maker(config: Config) -> async_sessionmaker[AsyncSession]:
    engine = create_async_engine(
        config.pg.dsn,
        echo=False,
    )
    return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
