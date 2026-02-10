import pytest

from domain.exceptions.counterparty import InvalidINN
from domain.value_objects.inn import INN


class TestINNCompany:
    """Тесты валидации ИНН юридических лиц (10 цифр)."""

    def test_valid_company_inn_sberbank(self) -> None:
        inn = INN("7707083893")
        assert inn.value == "7707083893"
        assert inn.entity_type == "company"

    def test_valid_company_inn_yandex(self) -> None:
        inn = INN("7736207543")
        assert inn.value == "7736207543"
        assert inn.entity_type == "company"

    def test_valid_company_inn_with_spaces(self) -> None:
        inn = INN("  7707083893  ")
        assert inn.value == "7707083893"

    def test_str_returns_value(self) -> None:
        inn = INN("7707083893")
        assert str(inn) == "7707083893"


class TestINNEntrepreneur:
    """Тесты валидации ИНН индивидуальных предпринимателей (12 цифр)."""

    def test_valid_entrepreneur_inn(self) -> None:
        inn = INN("500100732259")
        assert inn.value == "500100732259"
        assert inn.entity_type == "entrepreneur"

    def test_valid_entrepreneur_inn_2(self) -> None:
        inn = INN("773370857141")
        assert inn.value == "773370857141"
        assert inn.entity_type == "entrepreneur"


class TestINNInvalid:
    """Тесты невалидных ИНН."""

    def test_too_short(self) -> None:
        with pytest.raises(InvalidINN, match="10.*12.*цифр"):
            INN("123")

    def test_too_long(self) -> None:
        with pytest.raises(InvalidINN, match="10.*12.*цифр"):
            INN("12345678901234")

    def test_wrong_length_11_digits(self) -> None:
        with pytest.raises(InvalidINN, match="10.*12.*цифр"):
            INN("12345678901")

    def test_non_digit_characters(self) -> None:
        with pytest.raises(InvalidINN, match="только цифры"):
            INN("770708389A")

    def test_letters_only(self) -> None:
        with pytest.raises(InvalidINN, match="только цифры"):
            INN("abcdefghij")

    def test_empty_string(self) -> None:
        with pytest.raises(InvalidINN):
            INN("")

    def test_invalid_checksum_10_digits(self) -> None:
        with pytest.raises(InvalidINN, match="контрольная сумма"):
            INN("7707083890")

    def test_invalid_checksum_12_digits(self) -> None:
        with pytest.raises(InvalidINN, match="контрольная сумма"):
            INN("500100732250")

    def test_all_zeros_10(self) -> None:
        """ИНН из нулей — контрольная сумма может совпасть, но формально валиден."""
        inn = INN("0000000000")
        assert inn.value == "0000000000"

    def test_special_characters(self) -> None:
        with pytest.raises(InvalidINN, match="только цифры"):
            INN("7707-083-893")


class TestINNImmutability:
    """Тесты на неизменяемость value object."""

    def test_frozen(self) -> None:
        inn = INN("7707083893")
        with pytest.raises(AttributeError):
            inn.value = "other"  # type: ignore[misc]

    def test_equality(self) -> None:
        inn1 = INN("7707083893")
        inn2 = INN("7707083893")
        assert inn1 == inn2

    def test_inequality(self) -> None:
        inn1 = INN("7707083893")
        inn2 = INN("7736207543")
        assert inn1 != inn2
