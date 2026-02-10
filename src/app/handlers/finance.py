import logging

from aiogram import F, Router
from aiogram.enums import ParseMode
from aiogram.types import CallbackQuery
from dishka.integrations.aiogram import FromDishka

from app.formatters.finance_card import format_finance_card
from domain.exceptions.counterparty import APIUnavailable
from logic.services.counterparty import CounterpartyService

logger = logging.getLogger(__name__)

finance_router = Router(name="finance")


@finance_router.callback_query(F.data.startswith("fin:"))
async def handle_finance_callback(
    callback: CallbackQuery,
    counterparty_service: FromDishka[CounterpartyService],
) -> None:
    """Callback-хэндлер для кнопки «Финансы».

    Извлекает ИНН из callback_data (формат: "fin:{ИНН}"),
    запрашивает финансы через CounterpartyService, форматирует и отвечает.
    """
    await callback.answer()

    data = callback.data or ""
    inn = data.removeprefix("fin:")

    if not inn or not inn.isdigit():
        await callback.message.answer(  # type: ignore[union-attr]
            "❌ Ошибка: некорректные данные кнопки.",
            parse_mode=ParseMode.HTML,
        )
        return

    user = callback.from_user

    try:
        financial_data = await counterparty_service.get_finances(
            raw_inn=inn,
            user_id=user.id,
        )
    except APIUnavailable as e:
        await callback.message.answer(  # type: ignore[union-attr]
            f"⏳ {e}",
            parse_mode=ParseMode.HTML,
        )
        return
    except Exception:
        logger.exception("Ошибка при запросе финансов для ИНН %s", inn)
        await callback.message.answer(  # type: ignore[union-attr]
            "⚠️ Не удалось загрузить финансовые данные. Попробуйте позже.",
            parse_mode=ParseMode.HTML,
        )
        return

    card_text = format_finance_card(financial_data)
    await callback.message.answer(  # type: ignore[union-attr]
        card_text,
        parse_mode=ParseMode.HTML,
    )
