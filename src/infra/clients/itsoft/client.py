import logging
from dataclasses import dataclass

from infra.clients.base.cli import APIClient
from infra.clients.base.schemas import APIResponse
from infra.clients.itsoft.schemas import ItsoftFinResponse, ItsoftShortDataResponse

logger = logging.getLogger(__name__)


@dataclass
class ItsoftClient(APIClient):
    """HTTP-клиент для itsoft ЕГРЮЛ API.

    Эндпоинты:
    - /short_data/?{ИНН} — реквизиты + флаги (ИНН как голый query string)
    - /fin/?inn={ИНН} — финансы (ИНН как именованный параметр)
    """

    async def get_short_data(self, inn: str) -> ItsoftShortDataResponse | None:
        """Получить краткие реквизиты контрагента.

        Returns:
            ItsoftShortDataResponse или None если не найден.
        """
        response = await self._make_request("GET", f"/short_data/?{inn}")

        if isinstance(response, int):
            logger.warning("itsoft /short_data вернул статус %d для ИНН %s", response, inn)
            return None

        if not isinstance(response, APIResponse) or not isinstance(response.result, dict):
            logger.error("Неожиданный ответ от itsoft /short_data: %s", type(response))
            return None

        data = response.result

        # code=1 без данных = не найден
        if data.get("code") == 1 and "inn" not in data:
            return None

        return ItsoftShortDataResponse.model_validate(data)

    async def get_finances(self, inn: str) -> ItsoftFinResponse:
        """Получить финансовые данные контрагента.

        Returns:
            ItsoftFinResponse (может содержать пустой dict years).
        """
        response = await self._make_request("GET", "/fin/", params={"inn": inn})

        if isinstance(response, int):
            logger.warning("itsoft /fin вернул статус %d для ИНН %s", response, inn)
            return ItsoftFinResponse.model_validate({})

        if not isinstance(response, APIResponse) or not isinstance(response.result, dict):
            logger.error("Неожиданный ответ от itsoft /fin: %s", type(response))
            return ItsoftFinResponse.model_validate({})

        return ItsoftFinResponse.model_validate(response.result)
