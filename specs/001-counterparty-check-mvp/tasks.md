# Tasks: МВП — Проверка контрагентов по ИНН

**Input**: Design documents from `/specs/001-counterparty-check-mvp/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, quickstart.md

**Tests**: Не запрошены в спецификации. Тесты НЕ включены (кроме unit-тестов валидации ИНН — критичны для корректности).

**Organization**: Задачи сгруппированы по user stories для независимой реализации и тестирования.

---

## Phase 1: Setup

**Purpose**: Инициализация инфраструктуры проекта

- [x] T001 Создать `src/infra/clients/base/schemas.py` — dataclass `APIResponse(status: int, result: Any)` (импортируется в существующем `cli.py`, но файл отсутствует)
- [x] T002 Добавить `BotConfig(bot_token: str)` в `src/config.py` и включить в `Config`
- [x] T003 Обновить `.env.example` — убедиться что `BOT_TOKEN` задокументирован
- [x] T004 [P] Создать `src/domain/value_objects/inn.py` — value object INN с валидацией контрольных разрядов (10 цифр ЮЛ, 12 цифр ИП)
- [x] T005 [P] Создать `src/domain/exceptions/counterparty.py` — исключения: `CounterpartyNotFound`, `APILimitExceeded`, `APIUnavailable`, `InvalidINN`
- [x] T006 [P] Создать `tests/unit/test_inn_validation.py` — unit-тесты для валидации ИНН (валидные ЮЛ, валидные ИП, невалидные, граничные случаи)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Инфраструктура, которая ДОЛЖНА быть готова до реализации user stories

**CRITICAL**: Никакая user story не может начаться до завершения этой фазы

- [x] T007 Создать `src/infra/db/postgresql/models/user.py` — `UserORM(BaseORM)`: id (BIGINT PK, Telegram user ID), username, first_name, last_name, is_premium (bool, default False)
- [x] T008 [P] Создать `src/infra/db/postgresql/models/check.py` — `CheckORM(BaseORM)`: id (UUID PK), user_id (FK → users), inn (VARCHAR 12), check_type (VARCHAR 20). Index на (user_id, inn, created_at)
- [x] T009 Обновить `src/infra/db/postgresql/models/__init__.py` — импортировать `UserORM`, `CheckORM` для Alembic autogenerate
- [ ] T010 Создать Alembic-миграцию для таблиц `users` и `checks` через `make revision` *(требует Docker + PostgreSQL — выполнить при деплое)*
- [x] T011 [P] Создать `src/infra/repositories/user.py` — `UserRepository(BaseSQLAlchemyRepository)`: `get_or_create(telegram_id, username, first_name, last_name) -> UserORM`
- [x] T012 [P] Создать `src/infra/repositories/check.py` — `CheckRepository(BaseSQLAlchemyRepository)`: `create(user_id, inn, check_type)`, `count_unique_inn_today(user_id) -> int`, `has_checked_today(user_id, inn) -> bool`
- [x] T013 Создать `src/infra/clients/itsoft/schemas.py` — Pydantic-модели ответов itsoft: `ItsoftShortDataResponse` (с конвертацией 0/1→bool для флагов, code→entity_type), `ItsoftFinResponse` (динамический парсинг ключей-годов, str→int)
- [x] T014 Создать `src/infra/clients/itsoft/client.py` — `ItsoftClient(APIClient)`: `get_short_data(inn: str) -> ItsoftShortDataResponse`, `get_finances(inn: str) -> ItsoftFinResponse`. Base URL: `https://egrul.itsoft.ru`. API верифицирован через WebFetch (Postman MCP недоступен). Обнаружено: `end_date` — поле ликвидации, `code` отсутствует у активных ЮЛ.
- [x] T015 Создать `src/domain/entities/counterparty.py` — domain-модели: `Counterparty` (из ItsoftShortDataResponse), `FinancialYear`, `FinancialData` (с `has_income_drop` вычислением)
- [x] T016 Создать `src/logic/services/rate_limiter.py` — `RateLimitService`: проверка пользовательского лимита (5 ИНН/сутки через CheckRepository), глобального лимита itsoft (in-memory counter), `can_check(user_id, inn) -> bool`, `is_api_available() -> bool`, `increment_api_counter()`
- [x] T017 Создать `src/logic/services/counterparty.py` — `CounterpartyService`: `check_by_inn(inn: str, user_id: int) -> Counterparty` (валидация ИНН → проверка лимитов → запрос itsoft → сохранение check → return), `get_finances(inn: str, user_id: int) -> FinancialData`
- [x] T018 Расширить `src/logic/providers/base.py` — добавить в Dishka: `ItsoftClient` (Scope.APP), `UserRepository` (Scope.REQUEST), `CheckRepository` (Scope.REQUEST), `RateLimitService` (Scope.REQUEST), `CounterpartyService` (Scope.REQUEST)

**Checkpoint**: Фундамент готов — можно начинать user stories

---

## Phase 3: User Story 1 — Быстрая проверка по ИНН (Priority: P1) MVP

**Goal**: Пользователь отправляет ИНН → получает карточку с реквизитами и флагами недостоверности

**Independent Test**: Отправить боту `7707083893` → получить карточку Сбербанка с названием, адресом, руководителем, флагами

### Implementation for User Story 1

- [x] T019 [US1] Создать `src/app/formatters/company_card.py` — `format_company_card(counterparty: Counterparty) -> str`: HTML-форматирование карточки ЮЛ (наименование, ИНН, ОГРН, КПП, дата, адрес, руководитель, статус) + адаптированная карточка ИП (без КПП, руководителя). Флаги недостоверности с эмодзи-маркерами. Статус ликвидации определяется по `end_date`, не по `sv_status`.
- [x] T020 [P] [US1] Создать `src/app/keyboards/inline.py` — `get_card_keyboard(inn: str) -> InlineKeyboardMarkup`: кнопка «Финансы» с callback_data содержащим ИНН
- [x] T021 [US1] Создать `src/app/handlers/check.py` — хэндлер текстовых сообщений: валидация ИНН → CounterpartyService.check_by_inn → format_company_card → ответ с inline-клавиатурой. Обработка ошибок: InvalidINN, CounterpartyNotFound, APILimitExceeded, APIUnavailable → понятные сообщения
- [x] T022 [US1] Создать `src/app/bot.py` — точка входа: создание Bot, Dispatcher, подключение роутера check_router, настройка Dishka (`setup_dishka`), запуск polling. Файл содержит `if __name__ == "__main__"` для запуска через `python -m app.bot`
- [x] T023 [US1] Обновить `docker_compose/app.yaml` — заменить команду `uvicorn` на `python -m app.bot`, добавить PostgreSQL-сервис

**Checkpoint**: US1 полностью функциональна — бот принимает ИНН и возвращает карточку

---

## Phase 4: User Story 2 — Финансовая сводка (Priority: P2)

**Goal**: Кнопка «Финансы» → ленивая загрузка и отображение доходов/расходов/сотрудников за 3 года

**Independent Test**: Получить карточку → нажать «Финансы» → увидеть таблицу с числами

### Implementation for User Story 2

- [x] T024 [US2] Создать `src/app/formatters/finance_card.py` — `format_finance_card(data: FinancialData) -> str`: HTML-таблица с годами, доходами, расходами, сотрудниками, системой налогообложения. Предупреждение при падении доходов >50%
- [x] T025 [US2] Создать `src/app/handlers/finance.py` — callback-хэндлер для кнопки «Финансы»: извлечь ИНН из callback_data → CounterpartyService.get_finances → format_finance_card → ответ. Обработка: нет данных, API недоступен, лимит исчерпан

**Checkpoint**: US1 + US2 работают вместе — полный цикл: ИНН → карточка → финансы

---

## Phase 5: User Story 3 — /start и /help (Priority: P3)

**Goal**: Онбординг нового пользователя и справка

**Independent Test**: Отправить `/start` → получить приветствие с инструкцией

### Implementation for User Story 3

- [x] T026 [US3] Создать `src/app/handlers/start.py` — хэндлеры `/start` (приветственное сообщение с описанием бота и примером ИНН) и `/help` (список возможностей и формат ввода)
- [x] T027 [US3] Обновить `src/app/bot.py` — подключить start_router и finance_router к Dispatcher
- [x] T028 [US3] Добавить обработку невалидного ввода (не ИНН, не команда) в `src/app/handlers/check.py` — подсказка формата

**Checkpoint**: Все 3 user stories работают — бот полностью функционален

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Финальная доводка, затрагивающая все user stories

- [x] T029 [P] Добавить логирование в `src/logic/services/counterparty.py` и `src/logic/services/rate_limiter.py` — logging.getLogger(__name__) для ключевых операций (запросы API, лимиты, ошибки)
- [x] T030 [P] Создать `src/app/formatters/__init__.py`, `src/app/handlers/__init__.py`, `src/app/keyboards/__init__.py`, `src/logic/services/__init__.py`, `src/infra/clients/itsoft/__init__.py` — убедиться что все `__init__.py` на месте
- [ ] T031 Провести smoke-тест по quickstart.md: `/start` → ИНН Сбербанка → карточка → кнопка «Финансы» → финансы → невалидный ИНН → ошибка *(требует Docker + PostgreSQL + BOT_TOKEN)*
- [x] T032 [P] Проверить и обновить `.env.example` — убедиться что все переменные окружения задокументированы

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Нет зависимостей — можно начинать сразу
- **Foundational (Phase 2)**: Зависит от Setup (T001-T006) — БЛОКИРУЕТ все user stories
- **US1 (Phase 3)**: Зависит от Foundational (Phase 2)
- **US2 (Phase 4)**: Зависит от US1 (Phase 3) — использует inline-кнопки и bot.py созданные в US1
- **US3 (Phase 5)**: Зависит от US1 (Phase 3) — подключается к существующему bot.py
- **Polish (Phase 6)**: Зависит от всех user stories

### Within Each Phase

- Модели (ORM) → до репозиториев
- Репозитории → до сервисов
- Сервисы → до хэндлеров
- Форматтеры → параллельно с хэндлерами (разные файлы)

### Parallel Opportunities

```text
# Phase 1 — параллельно:
T004 (INN value object) || T005 (exceptions) || T006 (INN tests)

# Phase 2 — параллельно:
T007 (UserORM) || T008 (CheckORM)
T011 (UserRepo) || T012 (CheckRepo)

# Phase 3 — параллельно:
T019 (company_card formatter) || T020 (inline keyboard)

# Phase 6 — параллельно:
T029 (logging) || T030 (__init__.py) || T032 (.env.example)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T006)
2. Complete Phase 2: Foundational (T007-T018)
3. Complete Phase 3: User Story 1 (T019-T023)
4. **STOP and VALIDATE**: Отправить ИНН Сбербанка → получить карточку
5. Deploy if ready

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. + User Story 1 → **MVP!** Бот выдаёт карточки
3. + User Story 2 → Финансы по кнопке
4. + User Story 3 → Онбординг + справка
5. + Polish → Production-ready

---

## Notes

- [P] tasks = разные файлы, нет зависимостей
- [Story] label привязывает задачу к user story
- Каждая user story независимо тестируема
- ПЕРЕД реализацией T014 (ItsoftClient) — ОБЯЗАТЕЛЬНО верифицировать itsoft API через Postman MCP (Constitution Principle IV)
- Commit после каждой задачи или логической группы
- Остановка на любом checkpoint для валидации
