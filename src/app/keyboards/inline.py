from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def get_card_keyboard(inn: str) -> InlineKeyboardMarkup:
    """Inline-клавиатура для карточки контрагента.

    Содержит кнопку «Финансы» с callback_data = "fin:{ИНН}".
    """
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📊 Финансы",
                    callback_data=f"fin:{inn}",
                ),
            ],
        ],
    )
