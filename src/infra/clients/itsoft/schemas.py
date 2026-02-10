from typing import Any, Literal

from pydantic import BaseModel, field_validator, model_validator


class ItsoftShortDataResponse(BaseModel):
    """Pydantic-модель ответа itsoft /short_data.

    Обрабатывает особенности API:
    - code может отсутствовать (активное ЮЛ) или быть 1/2/3
    - Флаги недостоверности приходят как 0/1 (int) → конвертируем в bool
    - kpp="0" для ИП → конвертируем в None
    - end_date присутствует у прекративших деятельность
    """

    inn: str
    ogrn: str
    kpp: str | None = None
    short_name: str
    full_name: str
    reg_date: str
    end_date: str | None = None
    address: str = ""
    chief: str | None = None
    chief_position: str | None = None
    code: int | None = None
    invalid_address: int = 0
    invalid_address_msg: str = ""
    invalid_founder: int = 0
    invalid_founder_msg: str = ""
    invalid_chief: int = 0
    invalid_chief_msg: str = ""
    sv_status: int = 0
    sv_status_msg: str = ""

    @field_validator("kpp", mode="before")
    @classmethod
    def normalize_kpp(cls, v: Any) -> str | None:
        if v is None or v == "0" or v == "":
            return None
        return str(v)

    @property
    def entity_type(self) -> Literal["company", "entrepreneur"]:
        """Определить тип: ЮЛ или ИП.

        Логика: если code=3 или ИНН 12 цифр → ИП, иначе ЮЛ.
        """
        if self.code == 3:
            return "entrepreneur"
        if len(self.inn) == 12:
            return "entrepreneur"
        return "company"

    @property
    def is_active(self) -> bool:
        """Действующий субъект (нет end_date)."""
        return self.end_date is None

    @property
    def has_invalid_address(self) -> bool:
        return self.invalid_address == 1

    @property
    def has_invalid_founder(self) -> bool:
        return self.invalid_founder == 1

    @property
    def has_invalid_chief(self) -> bool:
        return self.invalid_chief == 1

    @property
    def has_sv_status(self) -> bool:
        return self.sv_status == 1


class ItsoftFinYearData(BaseModel):
    """Финансовые данные за один год."""

    income: int | None = None
    outcome: int | None = None
    n: int | None = None
    tax_system: str | None = None

    @field_validator("income", "outcome", "n", mode="before")
    @classmethod
    def str_to_int(cls, v: Any) -> int | None:
        if v is None or v == "":
            return None
        try:
            return int(v)
        except (ValueError, TypeError):
            return None

    @field_validator("tax_system", mode="before")
    @classmethod
    def normalize_tax_system(cls, v: Any) -> str | None:
        if v is None or v == "":
            return None
        return str(v)


class ItsoftFinResponse(BaseModel):
    """Pydantic-модель ответа itsoft /fin.

    Ответ — объект, где ключи-годы ("2018", "2019", ...),
    плюс массивы "msp" и "support" (игнорируем в MVP).
    """

    years: dict[int, ItsoftFinYearData]

    @model_validator(mode="before")
    @classmethod
    def parse_year_keys(cls, data: Any) -> dict[str, Any]:
        if not isinstance(data, dict):
            return {"years": {}}
        years: dict[int, Any] = {}
        for key, value in data.items():
            if key.isdigit() and isinstance(value, dict):
                years[int(key)] = value
        return {"years": years}
