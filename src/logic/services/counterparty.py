import logging
from dataclasses import dataclass

from domain.entities.counterparty import Counterparty, FinancialData
from domain.exceptions.counterparty import (
    APILimitExceeded,
    APIUnavailable,
    CounterpartyNotFound,
    InvalidINN,
)
from domain.value_objects.inn import INN
from infra.clients.itsoft.client import ItsoftClient
from infra.repositories.check import CheckRepository
from infra.repositories.user import UserRepository
from logic.services.rate_limiter import RateLimitService

logger = logging.getLogger(__name__)


@dataclass
class CounterpartyService:
    """Бизнес-логика проверки контрагентов.

    Оркестрирует: валидация ИНН → лимиты → запрос API → сохранение → возврат.
    """

    itsoft_client: ItsoftClient
    user_repo: UserRepository
    check_repo: CheckRepository
    rate_limiter: RateLimitService

    async def check_by_inn(
        self,
        raw_inn: str,
        user_id: int,
        username: str | None = None,
        first_name: str = "",
        last_name: str | None = None,
    ) -> Counterparty:
        """Проверить контрагента по ИНН.

        Args:
            raw_inn: ИНН в сыром виде (может содержать пробелы).
            user_id: Telegram user ID.
            username: Telegram username.
            first_name: Имя пользователя.
            last_name: Фамилия пользователя.

        Returns:
            Counterparty с данными контрагента.

        Raises:
            InvalidINN: Невалидный формат ИНН.
            APILimitExceeded: Лимит проверок исчерпан.
            APIUnavailable: itsoft API недоступен.
            CounterpartyNotFound: Контрагент не найден.
        """
        # 1. Валидация ИНН
        inn = INN(raw_inn)
        logger.info("Проверка ИНН %s пользователем %d", inn.value, user_id)

        # 2. Обеспечить пользователя в БД
        await self.user_repo.get_or_create(
            telegram_id=user_id,
            username=username,
            first_name=first_name or "Unknown",
            last_name=last_name,
        )

        # 3. Проверка пользовательского лимита
        can_check = await self.rate_limiter.can_check(user_id, inn.value)
        if not can_check:
            raise APILimitExceeded(
                "Вы исчерпали лимит бесплатных проверок (5 в сутки). "
                "Для снятия ограничений свяжитесь с администратором."
            )

        # 4. Проверка глобального лимита API
        if not self.rate_limiter.is_api_available():
            raise APIUnavailable(
                "Сервис временно недоступен, попробуйте завтра."
            )

        # 5. Запрос к itsoft API
        try:
            response = await self.itsoft_client.get_short_data(inn.value)
        except Exception as e:
            logger.exception("Ошибка при запросе itsoft /short_data: %s", e)
            raise APIUnavailable("Сервис временно недоступен. Попробуйте позже.") from e

        self.rate_limiter.increment_api_counter()

        if response is None:
            raise CounterpartyNotFound(
                f"Контрагент с ИНН {inn.value} не найден в ЕГРЮЛ/ЕГРИП."
            )

        # 6. Сохранить факт проверки
        await self.check_repo.create(user_id=user_id, inn=inn.value, check_type="card")

        # 7. Вернуть доменную модель
        return Counterparty.from_itsoft(response)

    async def get_finances(
        self,
        raw_inn: str,
        user_id: int,
    ) -> FinancialData:
        """Получить финансовые данные контрагента (ленивая загрузка).

        Args:
            raw_inn: ИНН.
            user_id: Telegram user ID.

        Returns:
            FinancialData с финансами за последние 3 года.

        Raises:
            APIUnavailable: itsoft API недоступен.
        """
        logger.info("Запрос финансов для ИНН %s пользователем %d", raw_inn, user_id)

        # Проверка глобального лимита
        if not self.rate_limiter.is_api_available():
            raise APIUnavailable(
                "Сервис временно недоступен, попробуйте завтра."
            )

        try:
            response = await self.itsoft_client.get_finances(raw_inn)
        except Exception as e:
            logger.exception("Ошибка при запросе itsoft /fin: %s", e)
            raise APIUnavailable("Сервис временно недоступен. Попробуйте позже.") from e

        self.rate_limiter.increment_api_counter()

        # Сохранить факт проверки финансов
        await self.check_repo.create(user_id=user_id, inn=raw_inn, check_type="finance")

        return FinancialData.from_itsoft(raw_inn, response)
