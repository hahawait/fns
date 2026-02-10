from dataclasses import dataclass
from typing import Literal

from domain.exceptions.counterparty import InvalidINN

# Весовые коэффициенты для проверки контрольных разрядов ИНН
_WEIGHTS_10 = (2, 4, 10, 3, 5, 9, 4, 6, 8)
_WEIGHTS_12_1 = (7, 2, 4, 10, 3, 5, 9, 4, 6, 8)
_WEIGHTS_12_2 = (3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8)


def _check_digit(digits: tuple[int, ...], weights: tuple[int, ...]) -> int:
    """Вычислить контрольную цифру по весовым коэффициентам."""
    return sum(d * w for d, w in zip(digits, weights)) % 11 % 10


@dataclass(frozen=True, slots=True)
class INN:
    """Value object для ИНН с валидацией контрольных разрядов.

    Поддерживает ИНН юридических лиц (10 цифр) и ИП (12 цифр).
    """

    value: str
    entity_type: Literal["company", "entrepreneur"]

    def __init__(self, raw: str) -> None:
        cleaned = raw.strip()

        if not cleaned.isdigit():
            raise InvalidINN(f"ИНН должен содержать только цифры: {raw}")

        length = len(cleaned)
        if length not in (10, 12):
            raise InvalidINN(
                f"ИНН должен содержать 10 (ЮЛ) или 12 (ИП) цифр, получено: {length}"
            )

        digits = tuple(int(c) for c in cleaned)

        if length == 10:
            expected = _check_digit(digits[:9], _WEIGHTS_10)
            if digits[9] != expected:
                raise InvalidINN(f"Неверная контрольная сумма ИНН: {raw}")
            entity_type = "company"
        else:
            expected_11 = _check_digit(digits[:10], _WEIGHTS_12_1)
            expected_12 = _check_digit(digits[:11], _WEIGHTS_12_2)
            if digits[10] != expected_11 or digits[11] != expected_12:
                raise InvalidINN(f"Неверная контрольная сумма ИНН: {raw}")
            entity_type = "entrepreneur"

        object.__setattr__(self, "value", cleaned)
        object.__setattr__(self, "entity_type", entity_type)

    def __str__(self) -> str:
        return self.value
