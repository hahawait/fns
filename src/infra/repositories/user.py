from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from infra.db.postgresql.models.user import UserORM
from infra.repositories.base.base import BaseSQLAlchemyRepository


@dataclass
class UserRepository(BaseSQLAlchemyRepository):
    async def get_or_create(
        self,
        telegram_id: int,
        username: str | None,
        first_name: str,
        last_name: str | None,
    ) -> UserORM:
        """Получить или создать пользователя по Telegram ID."""
        stmt = (
            insert(UserORM)
            .values(
                id=telegram_id,
                username=username,
                first_name=first_name,
                last_name=last_name,
            )
            .on_conflict_do_update(
                index_elements=[UserORM.id],
                set_={
                    "username": username,
                    "first_name": first_name,
                    "last_name": last_name,
                },
            )
            .returning(UserORM)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()
