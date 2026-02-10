from aiogram import Router
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import Message

start_router = Router(name="start")

START_MESSAGE = (
    "👋 <b>Добро пожаловать в FNS Bot!</b>\n\n"
    "Я помогу быстро проверить контрагента по ИНН.\n\n"
    "📌 <b>Как пользоваться:</b>\n"
    "Просто отправьте мне ИНН компании или ИП:\n"
    "• <b>10 цифр</b> — для юридических лиц\n"
    "• <b>12 цифр</b> — для индивидуальных предпринимателей\n\n"
    "📋 <b>Что вы получите:</b>\n"
    "• Краткую карточку с реквизитами\n"
    "• Флаги недостоверности (адрес, руководитель, учредитель)\n"
    "• Финансовую сводку за 3 года (по кнопке)\n\n"
    "💡 <b>Попробуйте:</b> <code>7707083893</code> (Сбербанк)\n\n"
    "ℹ️ Бесплатный лимит: 5 проверок в сутки."
)

HELP_MESSAGE = (
    "ℹ️ <b>Справка — FNS Bot</b>\n\n"
    "<b>Команды:</b>\n"
    "/start — приветствие и инструкция\n"
    "/help — эта справка\n\n"
    "<b>Проверка контрагента:</b>\n"
    "Отправьте ИНН — 10 цифр (ЮЛ) или 12 цифр (ИП).\n"
    "Бот вернёт карточку с реквизитами и флагами.\n"
    "Нажмите кнопку «Финансы» для финансовой сводки.\n\n"
    "<b>Лимиты:</b>\n"
    "• 5 уникальных ИНН в сутки (бесплатно)\n"
    "• Повторная проверка того же ИНН — не расходует лимит\n\n"
    "<b>Пример:</b> <code>7707083893</code>"
)


@start_router.message(Command("start"))
async def handle_start(message: Message) -> None:
    """Приветственное сообщение при /start."""
    await message.answer(START_MESSAGE, parse_mode=ParseMode.HTML)


@start_router.message(Command("help"))
async def handle_help(message: Message) -> None:
    """Справка при /help."""
    await message.answer(HELP_MESSAGE, parse_mode=ParseMode.HTML)
