# LexPlus Makefile
# Команды для разработки и деплоя

.PHONY: help run migrate makemigrations shell test docker-up docker-down createsuperuser

help:
	@echo "Команды LexPlus:"
	@echo "  make run           — запустить сервер разработки"
	@echo "  make migrate       — применить миграции"
	@echo "  make makemigrations— создать новые миграции"
	@echo "  make shell         — Django shell"
	@echo "  make test          — запустить тесты"
	@echo "  make docker-up     — запустить Docker"
	@echo "  make docker-down   — остановить Docker"
	@echo "  make createsuperuser— создать суперпользователя"
	@echo "  make parse-laws    — загрузить категории законов"
	@echo "  make install       — установить зависимости"

install:
	pip install -r requirements.txt

run:
	DJANGO_SETTINGS_MODULE=config.settings.development python manage.py runserver 0.0.0.0:8000

runasgi:
	DJANGO_SETTINGS_MODULE=config.settings.development daphne -b 0.0.0.0 -p 8000 config.asgi:application

migrate:
	DJANGO_SETTINGS_MODULE=config.settings.development python manage.py migrate

makemigrations:
	DJANGO_SETTINGS_MODULE=config.settings.development python manage.py makemigrations

shell:
	DJANGO_SETTINGS_MODULE=config.settings.development python manage.py shell_plus

test:
	DJANGO_SETTINGS_MODULE=config.settings.development python manage.py test apps --verbosity=2

createsuperuser:
	DJANGO_SETTINGS_MODULE=config.settings.development python manage.py createsuperuser

parse-laws:
	DJANGO_SETTINGS_MODULE=config.settings.development python manage.py parse_lexuz

collectstatic:
	DJANGO_SETTINGS_MODULE=config.settings.production python manage.py collectstatic --noinput

celery:
	celery -A config.celery worker --loglevel=info

celery-beat:
	celery -A config.celery beat --loglevel=info

docker-up:
	docker-compose up -d --build

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f web

docker-migrate:
	docker-compose exec web python manage.py migrate

lint:
	ruff check apps/ config/

format:
	ruff format apps/ config/
