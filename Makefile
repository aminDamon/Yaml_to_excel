.PHONY: help build up down test clean migrate

help: ## نمایش راهنما
	@echo "دستورات موجود:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## ساخت کانتینرها
	docker-compose build

up: ## راه‌اندازی پروژه
	docker-compose up -d

down: ## توقف پروژه
	docker-compose down

test: ## اجرای تست‌ها
	docker-compose exec web pytest --cov=app tests/

migrate: ## اجرای migration دیتابیس
	docker-compose exec web alembic upgrade head

makemigrations: ## ایجاد migration جدید
	docker-compose exec web alembic revision --autogenerate -m "$(message)"

logs: ## نمایش لاگ‌ها
	docker-compose logs -f

clean: ## پاک کردن کانتینرها و volume ها
	docker-compose down -v
	docker system prune -f

install: ## نصب وابستگی‌ها
	pip install -r requirements.txt

dev: ## راه‌اندازی محیط توسعه
	docker-compose up --build 