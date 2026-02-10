# Quickstart: МВП — Проверка контрагентов по ИНН

**Branch**: `001-counterparty-check-mvp` | **Date**: 2026-02-10

## Prerequisites

- Python 3.14+
- uv (package manager)
- Docker + docker-compose
- PostgreSQL (через docker-compose)
- Telegram Bot Token (получить через @BotFather)

## Setup

### 1. Клонировать и переключиться на ветку

```bash
git clone <repo-url> fns
cd fns
git checkout 001-counterparty-check-mvp
```

### 2. Установить зависимости

```bash
uv sync
```

### 3. Настроить окружение

```bash
cp .env.example .env
```

Заполнить в `.env`:

```
APP_MODE=DEV
APP_LOG_LEVEL=INFO
BOT_TOKEN=<токен от @BotFather>
PG_HOST=localhost
PG_PORT=5432
PG_USER=postgres
PG_PASSWORD=postgres
PG_NAME=fns_bot
```

### 4. Поднять PostgreSQL

```bash
docker compose -f docker_compose/app.yaml up -d postgres
```

Или использовать локальный PostgreSQL.

### 5. Применить миграции

```bash
make migrate
```

### 6. Запустить бота (локально)

```bash
PYTHONPATH=src python -m app.bot
```

### 7. Запустить через Docker

```bash
make image
make app
```

## Проверка работоспособности

1. Открыть Telegram, найти бота по имени.
2. Отправить `/start` — должно прийти приветственное сообщение.
3. Отправить `7707083893` (ИНН Сбербанка) — должна прийти карточка с реквизитами.
4. Нажать кнопку «Финансы» — должна прийти финансовая сводка за 3 года.
5. Отправить `123` — должно прийти сообщение об ошибке формата ИНН.

## Troubleshooting

| Проблема | Решение |
|----------|---------|
| `BOT_TOKEN is required` | Заполнить `BOT_TOKEN` в `.env` |
| `Connection refused` (PostgreSQL) | Проверить, что PostgreSQL запущен и доступен |
| `Сервис временно недоступен` | Исчерпан суточный лимит itsoft (100 запросов), подождать до завтра |
| Бот не отвечает | Проверить логи: `make app-logs` |
