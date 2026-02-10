from html import escape

from domain.entities.counterparty import FinancialData, FinancialYear


def format_finance_card(data: FinancialData) -> str:
    """Форматировать финансовую сводку в HTML для Telegram.

    Показывает: доходы, расходы, сотрудники, система налогообложения
    за последние 3 доступных года. Предупреждение при падении доходов >50%.
    """
    if not data.years:
        return (
            "📊 <b>Финансовые данные</b>\n\n"
            f"ИНН: <code>{escape(data.inn)}</code>\n\n"
            "Финансовые данные недоступны.\n"
            "Возможные причины: новая компания, ИП без отчётности, "
            "данные ещё не загружены в ЕГРЮЛ."
        )

    lines: list[str] = [
        f"📊 <b>Финансовая сводка</b>",
        f"ИНН: <code>{escape(data.inn)}</code>",
        "",
    ]

    for year in sorted(data.years, key=lambda y: y.year, reverse=True):
        lines.append(f"<b>━━━ {year.year} ━━━</b>")
        lines.append(f"  💰 Доходы: {_format_money(year.income)}")
        lines.append(f"  💸 Расходы: {_format_money(year.outcome)}")
        lines.append(f"  👥 Сотрудники: {_format_int(year.employees)}")
        if year.tax_system:
            lines.append(f"  📋 Налогообложение: {escape(year.tax_system)}")
        lines.append("")

    if data.has_income_drop:
        lines.append("⚠️ <b>Внимание:</b> падение доходов более 50% год к году!")

    return "\n".join(lines)


def _format_money(value: int | None) -> str:
    """Форматировать сумму в рублях с разделителями тысяч."""
    if value is None:
        return "нет данных"
    if value == 0:
        return "0 ₽"
    return f"{value:,} ₽".replace(",", " ")


def _format_int(value: int | None) -> str:
    """Форматировать целое число."""
    if value is None:
        return "нет данных"
    return str(value)
