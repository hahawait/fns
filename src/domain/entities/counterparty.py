from dataclasses import dataclass, field
from typing import Literal

from infra.clients.itsoft.schemas import ItsoftFinResponse, ItsoftShortDataResponse

# Справочник систем налогообложения itsoft
TAX_SYSTEMS: dict[str, str] = {
    "1": "ОСНО",
    "2": "УСН",
    "3": "ЕСХН",
    "4": "ПСН",
}


@dataclass(frozen=True, slots=True)
class Counterparty:
    """Доменная модель контрагента (ЮЛ или ИП)."""

    inn: str
    ogrn: str
    kpp: str | None
    full_name: str
    short_name: str
    reg_date: str
    end_date: str | None
    address: str
    chief: str | None
    chief_position: str | None
    entity_type: Literal["company", "entrepreneur"]
    is_active: bool
    invalid_address: bool
    invalid_address_msg: str | None
    invalid_founder: bool
    invalid_founder_msg: str | None
    invalid_chief: bool
    invalid_chief_msg: str | None
    sv_status: bool
    sv_status_msg: str | None

    @classmethod
    def from_itsoft(cls, data: ItsoftShortDataResponse) -> "Counterparty":
        """Создать Counterparty из ответа itsoft API."""
        return cls(
            inn=data.inn,
            ogrn=data.ogrn,
            kpp=data.kpp,
            full_name=data.full_name,
            short_name=data.short_name,
            reg_date=data.reg_date,
            end_date=data.end_date,
            address=data.address or "Нет данных",
            chief=data.chief or None,
            chief_position=data.chief_position or None,
            entity_type=data.entity_type,
            is_active=data.is_active,
            invalid_address=data.has_invalid_address,
            invalid_address_msg=data.invalid_address_msg or None,
            invalid_founder=data.has_invalid_founder,
            invalid_founder_msg=data.invalid_founder_msg or None,
            invalid_chief=data.has_invalid_chief,
            invalid_chief_msg=data.invalid_chief_msg or None,
            sv_status=data.has_sv_status,
            sv_status_msg=data.sv_status_msg or None,
        )


@dataclass(frozen=True, slots=True)
class FinancialYear:
    """Финансовые данные за один год."""

    year: int
    income: int | None
    outcome: int | None
    employees: int | None
    tax_system: str | None


@dataclass(frozen=True, slots=True)
class FinancialData:
    """Агрегированные финансовые данные контрагента."""

    inn: str
    years: list[FinancialYear] = field(default_factory=list)

    @property
    def has_income_drop(self) -> bool:
        """Падение доходов > 50% год к году."""
        sorted_years = sorted(
            (y for y in self.years if y.income is not None),
            key=lambda y: y.year,
        )
        for i in range(1, len(sorted_years)):
            prev = sorted_years[i - 1].income
            curr = sorted_years[i].income
            if prev and curr and prev > 0 and curr < prev * 0.5:
                return True
        return False

    @classmethod
    def from_itsoft(cls, inn: str, data: ItsoftFinResponse) -> "FinancialData":
        """Создать FinancialData из ответа itsoft API."""
        years: list[FinancialYear] = []
        # Берём последние 3 года, сортируем по убыванию
        sorted_year_keys = sorted(data.years.keys(), reverse=True)[:3]
        for year_num in sorted_year_keys:
            year_data = data.years[year_num]
            tax_name = TAX_SYSTEMS.get(year_data.tax_system or "", year_data.tax_system)
            years.append(
                FinancialYear(
                    year=year_num,
                    income=year_data.income,
                    outcome=year_data.outcome,
                    employees=year_data.n,
                    tax_system=tax_name,
                )
            )
        return cls(inn=inn, years=years)
