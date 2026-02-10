# Data Model: МВП — Проверка контрагентов по ИНН

**Branch**: `001-counterparty-check-mvp` | **Date**: 2026-02-10

## Database Entities (PostgreSQL)

### users

Пользователи Telegram-бота.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK | Telegram user ID (натуральный ключ) |
| username | VARCHAR(255) | NULLABLE | Telegram username |
| first_name | VARCHAR(255) | NOT NULL | Имя из Telegram |
| last_name | VARCHAR(255) | NULLABLE | Фамилия из Telegram |
| is_premium | BOOLEAN | NOT NULL, DEFAULT false | Платный доступ |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Дата первого использования |
| updated_at | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Дата обновления |

**Identity**: `id` = Telegram user ID (уникален глобально).
**Note**: `is_premium` = true снимает лимит 5 проверок/сутки. Механизм оплаты за рамками MVP.

### checks

Факты проверки контрагентов. Используется для подсчёта дневного лимита.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK, DEFAULT gen_random_uuid() | Суррогатный ключ |
| user_id | BIGINT | FK → users.id, NOT NULL | Кто проверял |
| inn | VARCHAR(12) | NOT NULL | ИНН проверяемого контрагента |
| check_type | VARCHAR(20) | NOT NULL | Тип: `card`, `finance` |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Дата/время проверки |
| updated_at | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Дата обновления |

**Index**: `(user_id, inn, created_at)` — для быстрого подсчёта уникальных ИНН за сутки.
**Лимит**: COUNT(DISTINCT inn) WHERE user_id = X AND created_at >= today() — не более 5 для бесплатных.

## Domain Entities (Pydantic — не хранятся в БД)

### Counterparty (ответ itsoft /short_data)

| Field | Type | Source | Description |
|-------|------|--------|-------------|
| inn | str | `inn` | ИНН |
| ogrn | str | `ogrn` | ОГРН |
| kpp | str \| None | `kpp` | КПП (None для ИП) |
| full_name | str | `full_name` | Полное наименование |
| short_name | str | `short_name` | Сокращённое наименование |
| reg_date | str | `reg_date` | Дата регистрации |
| address | str | `address` | Юридический адрес |
| chief | str \| None | `chief` | ФИО руководителя (None для ИП) |
| chief_position | str \| None | `chief_position` | Должность руководителя |
| entity_type | Literal["company", "entrepreneur"] | `code` (2→company, 3→entrepreneur) | Тип: ЮЛ или ИП |
| invalid_address | bool | `invalid_address` (0/1→bool) | Флаг недостоверности адреса |
| invalid_address_msg | str \| None | `invalid_address_msg` | Описание проблемы |
| invalid_founder | bool | `invalid_founder` (0/1→bool) | Флаг недостоверности учредителя |
| invalid_founder_msg | str \| None | `invalid_founder_msg` | Описание проблемы |
| invalid_chief | bool | `invalid_chief` (0/1→bool) | Флаг недостоверности руководителя |
| invalid_chief_msg | str \| None | `invalid_chief_msg` | Описание проблемы |
| sv_status | bool | `sv_status` (0/1→bool) | Особые отметки статуса |
| sv_status_msg | str \| None | `sv_status_msg` | Описание статуса |

### FinancialYear (ответ itsoft /fin, одна запись за год)

| Field | Type | Source | Description |
|-------|------|--------|-------------|
| year | int | ключ объекта ("2023") | Год |
| income | int \| None | `income` (str→int) | Доходы, руб. |
| outcome | int \| None | `outcome` (str→int) | Расходы, руб. |
| employees | int \| None | `n` (str→int) | Сотрудники (СЧР) |
| tax_system | str \| None | `tax_system` (код→название) | Система налогообложения |

### FinancialData (агрегат по годам)

| Field | Type | Description |
|-------|------|-------------|
| inn | str | ИНН |
| years | list[FinancialYear] | Данные по годам (последние 3) |
| has_income_drop | bool | Падение доходов >50% год к году |

## Relationships

```text
users 1──∞ checks
```

- Один пользователь → много проверок.
- Контрагент НЕ хранится в БД (приходит из API, не кешируется в MVP).

## State Transitions

### User Access

```
new_user → free (5 проверок/сутки)
free → limit_reached (при 5 уникальных ИНН за сутки)
limit_reached → free (на следующие сутки, автоматически)
free/limit_reached → premium (ручное переключение, за рамками MVP)
premium → без лимитов
```

## Validation Rules

- **INN**: 10 цифр (ЮЛ) или 12 цифр (ИП), проверка контрольных разрядов.
- **check_type**: enum `card` | `finance`.
- **user_id**: Telegram user ID — положительное целое число.
