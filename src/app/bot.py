import asyncio
import logging

from aiogram import Bot, Dispatcher
from dishka import make_async_container
from dishka.integrations.aiogram import setup_dishka

from app.handlers.check import check_router
from app.handlers.finance import finance_router
from app.handlers.start import start_router
from config import get_config
from logic.providers.base import BaseProvider

logger = logging.getLogger(__name__)


def _setup_logging() -> None:
    config = get_config()
    logging.basicConfig(
        level=config.app.app_log_level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


async def main() -> None:
    _setup_logging()
    config = get_config()

    logger.info("Запуск FNS Bot (mode=%s)", config.app.app_mode)

    bot = Bot(token=config.bot.bot_token)
    dp = Dispatcher()

    # Роутеры (порядок важен — check_router ПОСЛЕДНИМ, он ловит все сообщения)
    dp.include_router(start_router)
    dp.include_router(finance_router)
    dp.include_router(check_router)

    # Dishka DI
    container = make_async_container(BaseProvider())
    setup_dishka(container=container, router=dp, auto_inject=True)
    dp.shutdown.register(container.close)

    logger.info("Бот запущен, начинаю polling...")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
