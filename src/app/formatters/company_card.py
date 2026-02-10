from html import escape

from domain.entities.counterparty import Counterparty


def format_company_card(c: Counterparty) -> str:
    """Форматировать карточку контрагента в HTML для Telegram.

    Адаптирует отображение для ЮЛ и ИП:
    - ИП: без КПП, руководителя
    - ЮЛ: полный набор полей

    Флаги недостоверности выделяются эмодзи-маркерами.
    """
    is_ip = c.entity_type == "entrepreneur"
    entity_label = "ИП" if is_ip else "ЮЛ"

    # Статус
    if c.is_active:
        status = "✅ Действующая" if not is_ip else "✅ Действующий"
    else:
        status = "❌ Ликвидирована" if not is_ip else "❌ Прекратил деятельность"
        if c.end_date:
            status += f" ({c.end_date})"

    lines: list[str] = [
        f"<b>{escape(c.short_name)}</b>",
        "",
        f"📋 <b>Тип:</b> {entity_label}",
        f"🔢 <b>ИНН:</b> <code>{escape(c.inn)}</code>",
        f"🔢 <b>ОГРН:</b> <code>{escape(c.ogrn)}</code>",
    ]

    if c.kpp:
        lines.append(f"🔢 <b>КПП:</b> <code>{escape(c.kpp)}</code>")

    lines.extend([
        f"📅 <b>Дата регистрации:</b> {escape(c.reg_date)}",
        f"📍 <b>Адрес:</b> {escape(c.address)}",
    ])

    # Руководитель — только для ЮЛ
    if not is_ip and c.chief:
        chief_line = f"👤 <b>Руководитель:</b> {escape(c.chief)}"
        if c.chief_position:
            chief_line += f" ({escape(c.chief_position)})"
        lines.append(chief_line)

    lines.extend(["", f"📊 <b>Статус:</b> {status}"])

    # Флаги недостоверности
    warnings = _format_warnings(c)
    if warnings:
        lines.extend(["", "⚠️ <b>Предупреждения:</b>", *warnings])

    return "\n".join(lines)


def _format_warnings(c: Counterparty) -> list[str]:
    """Собрать список предупреждений (флаги недостоверности)."""
    warnings: list[str] = []

    if c.invalid_address:
        msg = escape(c.invalid_address_msg) if c.invalid_address_msg else "Недостоверный адрес"
        warnings.append(f"  ⚠️ <b>Адрес:</b> {msg}")

    if c.invalid_chief:
        msg = escape(c.invalid_chief_msg) if c.invalid_chief_msg else "Недостоверный руководитель"
        warnings.append(f"  ⚠️ <b>Руководитель:</b> {msg}")

    if c.invalid_founder:
        msg = escape(c.invalid_founder_msg) if c.invalid_founder_msg else "Недостоверный учредитель"
        warnings.append(f"  ⚠️ <b>Учредитель:</b> {msg}")

    if c.sv_status:
        msg = escape(c.sv_status_msg) if c.sv_status_msg else "Есть сведения о статусе"
        warnings.append(f"  ⚠️ <b>Статус:</b> {msg}")

    return warnings
