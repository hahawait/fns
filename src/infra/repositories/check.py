from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import func, select

from infra.db.postgresql.models.check import CheckORM
from infra.repositories.base.base import BaseSQLAlchemyRepository


@dataclass
class CheckRepository(BaseSQLAlchemyRepository):
    async def create(self, user_id: int, inn: str, check_type: str) -> CheckORM:
        """Создать запись проверки."""
        check = CheckORM(user_id=user_id, inn=inn, check_type=check_type)
        self.session.add(check)
        await self.session.flush()
        return check

    async def count_unique_inn_today(self, user_id: int) -> int:
        """Подсчитать количество уникальных ИНН, проверенных пользователем за сегодня."""
        today_start = datetime.now(UTC).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        stmt = (
            select(func.count(func.distinct(CheckORM.inn)))
            .where(CheckORM.user_id == user_id)
            .where(CheckORM.created_at >= today_start)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def has_checked_today(self, user_id: int, inn: str) -> bool:
        """Проверить, запрашивал ли пользователь этот ИНН сегодня."""
        today_start = datetime.now(UTC).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        stmt = (
            select(func.count())
            .where(CheckORM.user_id == user_id)
            .where(CheckORM.inn == inn)
            .where(CheckORM.created_at >= today_start)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one() > 0
