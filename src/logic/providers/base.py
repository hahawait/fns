from typing import AsyncIterable

from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from config import Config, get_config
from infra.clients.itsoft.client import ItsoftClient
from infra.db.postgresql.database import session_maker
from infra.repositories.check import CheckRepository
from infra.repositories.user import UserRepository
from logic.services.counterparty import CounterpartyService
from logic.services.rate_limiter import RateLimitService

ITSOFT_BASE_URL = "https://egrul.itsoft.ru"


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

    @provide(scope=Scope.APP)
    async def itsoft_client(self) -> AsyncIterable[ItsoftClient]:
        client = ItsoftClient(base_url=ITSOFT_BASE_URL)
        async with client:
            yield client

    @provide(scope=Scope.REQUEST)
    def user_repo(self, session: AsyncSession) -> UserRepository:
        return UserRepository(session=session)

    @provide(scope=Scope.REQUEST)
    def check_repo(self, session: AsyncSession) -> CheckRepository:
        return CheckRepository(session=session)

    @provide(scope=Scope.REQUEST)
    def rate_limiter(self, check_repo: CheckRepository) -> RateLimitService:
        return RateLimitService(check_repo=check_repo)

    @provide(scope=Scope.REQUEST)
    def counterparty_service(
        self,
        itsoft_client: ItsoftClient,
        user_repo: UserRepository,
        check_repo: CheckRepository,
        rate_limiter: RateLimitService,
    ) -> CounterpartyService:
        return CounterpartyService(
            itsoft_client=itsoft_client,
            user_repo=user_repo,
            check_repo=check_repo,
            rate_limiter=rate_limiter,
        )
