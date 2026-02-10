import logging

from aiogram import Router
from aiogram.enums import ParseMode
from aiogram.types import Message
from dishka.integrations.aiogram import FromDishka

from app.formatters.company_card import format_company_card
from app.keyboards.inline import get_card_keyboard
from domain.exceptions.counterparty import (
    APILimitExceeded,
    APIUnavailable,
    CounterpartyNotFound,
    InvalidINN,
)
from logic.services.counterparty import CounterpartyService

logger = logging.getLogger(__name__)

check_router = Router(name="check")


@check_router.message()
async def handle_inn_check(
    message: Message,
    counterparty_service: FromDishka[CounterpartyService],
) -> None:
    """Обработка текстового сообщения как ИНН.

    Этот хэндлер должен быть подключён ПОСЛЕДНИМ — он ловит все текстовые сообщения,
    которые не обработаны другими хэндлерами (команды, callback).
    """
    text = (message.text or "").strip()
    if not text:
        return

    # Быстрая проверка — если не похоже на ИНН, подсказать
    if not text.isdigit():
        await message.answer(
            "❓ Я понимаю только ИНН.\n"
            "Отправьте <b>10 цифр</b> (ЮЛ) или <b>12 цифр</b> (ИП).\n\n"
            "Пример: <code>7707083893</code>",
            parse_mode=ParseMode.HTML,
        )
        return

    user = message.from_user
    if user is None:
        return

    try:
        counterparty = await counterparty_service.check_by_inn(
            raw_inn=text,
            user_id=user.id,
            username=user.username,
            first_name=user.first_name or "",
            last_name=user.last_name,
        )
    except InvalidINN:
        await message.answer(
            "❌ <b>Неверный формат ИНН</b>\n\n"
            "ИНН должен содержать <b>10 цифр</b> (ЮЛ) или <b>12 цифр</b> (ИП) "
            "и проходить проверку контрольных разрядов.\n\n"
            f"Вы отправили: <code>{text}</code>",
            parse_mode=ParseMode.HTML,
        )
        return
    except APILimitExceeded as e:
        await message.answer(
            f"🚫 <b>Лимит исчерпан</b>\n\n{e}",
            parse_mode=ParseMode.HTML,
        )
        return
    except APIUnavailable as e:
        await message.answer(
            f"⏳ {e}",
            parse_mode=ParseMode.HTML,
        )
        return
    except CounterpartyNotFound:
        await message.answer(
            f"🔍 Контрагент с ИНН <code>{text}</code> не найден в ЕГРЮЛ/ЕГРИП.",
            parse_mode=ParseMode.HTML,
        )
        return
    except Exception:
        logger.exception("Неожиданная ошибка при проверке ИНН %s", text)
        await message.answer(
            "⚠️ Произошла ошибка. Попробуйте позже.",
            parse_mode=ParseMode.HTML,
        )
        return

    card_text = format_company_card(counterparty)
    keyboard = get_card_keyboard(counterparty.inn)

    await message.answer(
        card_text,
        parse_mode=ParseMode.HTML,
        reply_markup=keyboard,
    )
