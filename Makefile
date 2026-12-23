
.PHONY: install infra-up infra-down infra-logs test lint format check

install:
	uv sync

infra-up:
	docker compose --env-file .env -f deploy/docker-compose.yml up -d

infra-down:
	docker compose --env-file .env -f deploy/docker-compose.yml down

infra-logs:
	docker compose --env-file .env -f deploy/docker-compose.yml logs -f

test:
	uv run pytest

lint:
	uv run ruff check src tests

format:
	uv run ruff format src tests

check: lint test

