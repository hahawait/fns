class InvalidINN(ValueError):
    """ИНН не прошёл валидацию формата или контрольных разрядов."""


class CounterpartyNotFound(Exception):
    """Контрагент с указанным ИНН не найден в ЕГРЮЛ/ЕГРИП."""


class APILimitExceeded(Exception):
    """Превышен лимит запросов (пользовательский или глобальный)."""

    def __init__(self, message: str = "Лимит запросов исчерпан") -> None:
        super().__init__(message)


class APIUnavailable(Exception):
    """Внешний API недоступен или вернул ошибку."""

    def __init__(self, message: str = "Сервис временно недоступен") -> None:
        super().__init__(message)
