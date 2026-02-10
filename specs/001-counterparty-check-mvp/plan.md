# Implementation Plan: МВП — Проверка контрагентов по ИНН

**Branch**: `001-counterparty-check-mvp` | **Date**: 2026-02-10 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-counterparty-check-mvp/spec.md`

## Summary

Telegram-бот для быстрой проверки контрагентов по ИНН. MVP работает на бесплатном API itsoft (100 запросов/сутки): краткая карточка с реквизитами и флагами недостоверности + ленивая загрузка финансовой сводки по кнопке. Лимит: 5 уникальных проверок/сутки на пользователя с freemium-моделью.

## Technical Context

**Language/Version**: Python 3.14
**Primary Dependencies**: aiogram 3.24+ (Telegram), aiohttp 3.13+ (HTTP-клиент), SQLAlchemy 2.0+ async (ORM), Dishka 1.7+ (DI), Pydantic 2.12+ (валидация), pydantic-settings 2.12+ (конфигурация)
**Storage**: PostgreSQL (asyncpg 0.31+), Alembic 1.18+ (миграции)
**Testing**: pytest + pytest-asyncio
**Target Platform**: Linux server (Docker)
**Project Type**: Single project — Telegram-бот
**Performance Goals**: Ответ на ИНН-запрос < 5 секунд
**Constraints**: itsoft API — 100 запросов/сутки (глобально), без API-ключа; 5 уникальных ИНН/сутки на пользователя
**Scale/Scope**: До 20 активных пользователей, ~100 проверок/сутки

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Принцип | Статус | Комментарий |
|---------|--------|-------------|
| I. Чистая слоистая архитектура | ✅ PASS | Структура `domain → infra → logic → app` сохранена |
| II. Строгая типизация и валидация | ✅ PASS | Pydantic v2 для DTO ответов API, type hints везде |
| III. Async-First | ✅ PASS | aiogram + aiohttp + asyncpg — полностью async |
| IV. API через Postman (NON-NEGOTIABLE) | ✅ PASS | Перед кодом — верификация itsoft эндпоинтов через Postman MCP |
| V. Безопасность | ✅ PASS | BOT_TOKEN через .env, SQL через ORM, валидация ИНН |
| VI. Простота (KISS/YAGNI) | ✅ PASS | Один API (itsoft), минимум сущностей, без кеширования |
| VII. Документация API | ✅ PASS | `docs/api/itsoft/` уже содержит документацию |

## Project Structure

### Documentation (this feature)

```text
specs/001-counterparty-check-mvp/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md
```

### Source Code (repository root)

```text
src/
├── app/
│   ├── __init__.py
│   ├── bot.py                          # Точка входа: создание бота, подключение роутеров
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── start.py                    # /start, /help
│   │   ├── check.py                    # Обработка ИНН → карточка
│   │   └── finance.py                  # Callback «Финансы»
│   ├── keyboards/
│   │   ├── __init__.py
│   │   └── inline.py                   # Inline-кнопки (Финансы)
│   └── formatters/
│       ├── __init__.py
│       ├── company_card.py             # Форматирование карточки ЮЛ/ИП
│       └── finance_card.py             # Форматирование финансов
├── config.py                           # Существующий — добавить BotConfig
├── domain/
│   ├── __init__.py
│   ├── entities/
│   │   ├── __init__.py
│   │   └── counterparty.py            # Counterparty, FinancialData — domain-модели
│   ├── exceptions/
│   │   ├── __init__.py
│   │   └── counterparty.py            # CounterpartyNotFound, APILimitExceeded
│   └── value_objects/
│       ├── __init__.py
│       └── inn.py                      # INN value object с валидацией
├── infra/
│   ├── __init__.py
│   ├── clients/
│   │   ├── __init__.py
│   │   ├── base/
│   │   │   ├── __init__.py
│   │   │   ├── cli.py                  # Существующий APIClient
│   │   │   └── schemas.py              # APIResponse (создать — сейчас отсутствует)
│   │   └── itsoft/
│   │       ├── __init__.py
│   │       ├── client.py               # ItsoftClient(APIClient) — short_data + fin
│   │       └── schemas.py              # Pydantic-модели ответов itsoft
│   ├── db/
│   │   └── postgresql/
│   │       ├── database.py             # Существующий
│   │       ├── models/
│   │       │   ├── __init__.py
│   │       │   ├── base.py             # Существующий BaseORM
│   │       │   ├── user.py             # UserORM
│   │       │   └── check.py            # CheckORM
│   │       └── migrations/             # Alembic — существующий
│   └── repositories/
│       ├── __init__.py
│       ├── base/
│       │   ├── __init__.py
│       │   └── base.py                 # Существующий BaseSQLAlchemyRepository
│       ├── user.py                     # UserRepository
│       └── check.py                    # CheckRepository
├── logic/
│   ├── __init__.py
│   ├── providers/
│   │   ├── __init__.py
│   │   └── base.py                     # Существующий BaseProvider — расширить
│   └── services/
│       ├── __init__.py
│       ├── counterparty.py             # CounterpartyService — бизнес-логика проверки
│       └── rate_limiter.py             # RateLimitService — лимиты пользователя + API
└── __init__.py

tests/
├── unit/
│   ├── test_inn_validation.py
│   └── test_rate_limiter.py
└── conftest.py
```

**Structure Decision**: Используется существующая слоистая структура проекта (`domain → infra → logic → app`). Новые модули добавляются в соответствующие слои. Точка входа бота — `src/app/bot.py` (замена текущего uvicorn-стартера).

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Нет нарушений | — | — |
