
.DEFAULT_GOAL := help

COMPOSE := docker compose --env-file .env

.PHONY: help init-env check-env doctor \
        install backend-install frontend-install \
        up up-build down restart status config \
        logs logs-backend logs-frontend \
        backend-dev frontend-dev \
        test test-backend lint format format-check \
        build-frontend validate clean

help: ## Display available commands
	@grep -E '^[a-zA-Z0-9_-]+:.*?## ' Makefile | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  %-20s %s\n", $$1, $$2}'

init-env: ## Create local .env from .env.example
	@test -f .env || cp .env.example .env
	@echo "Local .env is ready. Review its values before starting."

check-env: ## Verify local environment file exists
	@test -f .env || (echo "ERROR: .env is missing. Run make init-env."; exit 1)
	@echo ".env found."

doctor: ## Check required development tools
	@command -v docker >/dev/null || (echo "docker is missing"; exit 1)
	@command -v uv >/dev/null || (echo "uv is missing"; exit 1)
	@command -v pnpm >/dev/null || (echo "pnpm is missing"; exit 1)
	@docker compose version
	@uv --version
	@pnpm --version

backend-install: ## Install backend dependencies with uv
	cd backend && uv sync

frontend-install: ## Install frontend dependencies with pnpm
	cd frontend && pnpm install

install: backend-install frontend-install ## Install all project dependencies

config: check-env ## Validate Docker Compose configuration
	$(COMPOSE) config --quiet

up: check-env ## Start local infrastructure and applications
	$(COMPOSE) up -d

up-build: check-env ## Build and start all containers
	$(COMPOSE) up -d --build

down: check-env ## Stop containers without deleting persistent data
	$(COMPOSE) down

restart: down up ## Restart containers

status: check-env ## Display container status
	$(COMPOSE) ps

logs: check-env ## Follow all container logs
	$(COMPOSE) logs -f --tail=100

logs-backend: check-env ## Follow backend logs
	$(COMPOSE) logs -f --tail=100 backend

logs-frontend: check-env ## Follow frontend logs
	$(COMPOSE) logs -f --tail=100 frontend

backend-dev: ## Run backend locally
	cd backend && uv run --env-file ../.env uvicorn agent_fabric.main:app --reload --host 0.0.0.0 --port 8000

frontend-dev: ## Run frontend locally
	cd frontend && VITE_API_PROXY_TARGET=http://localhost:8000 pnpm dev -- --host 0.0.0.0

test-backend: ## Run backend tests
	cd backend && uv run pytest -v

test: test-backend ## Run project tests

lint: ## Check backend code with Ruff
	cd backend && uv run ruff check src tests

format: ## Format backend code with Ruff
	cd backend && uv run ruff format src tests

format-check: ## Check backend formatting
	cd backend && uv run ruff format --check src tests

build-frontend: ## Build frontend for production
	cd frontend && pnpm build

validate: config test-backend lint format-check build-frontend ## Run initial project validation
	@echo "Agent Fabric validation completed."

clean: ## Remove local build and cache artifacts
	rm -rf backend/.pytest_cache backend/.mypy_cache backend/.ruff_cache
	rm -rf frontend/dist frontend/node_modules/.vite
	@echo "Local build artifacts cleaned. Docker volumes were preserved."

