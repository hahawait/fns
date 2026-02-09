DC = docker compose
APP_FILE = docker_compose/app.yaml
CREATE_MIGRATIONS_FILE = docker_compose/revision.yaml
RUN_MIGRATIONS_FILE = docker_compose/migrate.yaml
TEST_FILE = docker_compose/test.yaml
ENV = --env-file .env
APP_CONTAINER = fns-bot

image:
	docker build -t fns-bot-image .

app:
	${DC} -f ${APP_FILE} ${ENV} up --build -d

revision:
	${DC} -f ${CREATE_MIGRATIONS_FILE} ${ENV} up --build -d

migrate:
	${DC} -f ${RUN_MIGRATIONS_FILE} ${ENV} up --build -d

app-logs:
	docker logs ${APP_CONTAINER} -f

test:
	${DC} -f ${TEST_FILE} ${ENV} up --build
