import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime

from infra.repositories.check import CheckRepository

logger = logging.getLogger(__name__)

# Лимиты
USER_DAILY_LIMIT = 5  # Уникальных ИНН на пользователя в сутки
API_DAILY_LIMIT = 100  # Запросов к itsoft API в сутки (глобально)


@dataclass
class _GlobalCounter:
    """In-memory счётчик глобальных запросов к itsoft API.

    Сбрасывается при перезапуске — для MVP достаточно.
    """

    count: int = 0
    reset_date: str = ""

    def _ensure_today(self) -> None:
        today = datetime.now(UTC).strftime("%Y-%m-%d")
        if self.reset_date != today:
            self.count = 0
            self.reset_date = today

    def increment(self) -> None:
        self._ensure_today()
        self.count += 1

    def is_available(self) -> bool:
        self._ensure_today()
        return self.count < API_DAILY_LIMIT


# Синглтон — один на весь процесс
_global_counter = _GlobalCounter()


@dataclass
class RateLimitService:
    """Сервис проверки лимитов: пользовательский (через БД) и глобальный (in-memory)."""

    check_repo: CheckRepository

    async def can_check(self, user_id: int, inn: str) -> bool:
        """Может ли пользователь выполнить проверку этого ИНН?

        Возвращает True если:
        - Пользователь уже проверял этот ИНН сегодня (не расходует лимит)
        - Или у пользователя осталось менее 5 уникальных ИНН за сутки
        """
        # Повторная проверка того же ИНН — бесплатно
        already_checked = await self.check_repo.has_checked_today(user_id, inn)
        if already_checked:
            return True

        unique_count = await self.check_repo.count_unique_inn_today(user_id)
        if unique_count >= USER_DAILY_LIMIT:
            logger.info(
                "Пользователь %d достиг лимита: %d/%d ИНН за сутки",
                user_id, unique_count, USER_DAILY_LIMIT,
            )
            return False

        return True

    def is_api_available(self) -> bool:
        """Доступен ли itsoft API (не исчерпан глобальный лимит)?"""
        available = _global_counter.is_available()
        if not available:
            logger.warning(
                "Глобальный лимит itsoft исчерпан: %d/%d",
                _global_counter.count, API_DAILY_LIMIT,
            )
        return available

    def increment_api_counter(self) -> None:
        """Инкрементировать счётчик глобальных запросов."""
        _global_counter.increment()
