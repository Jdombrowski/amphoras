.PHONY: help init sync fernet up down logs reset shell fmt lint test fetch-breweries

help: ## Show this help
	@awk ' \
		BEGIN { \
			FS = ":.*##"; \
			printf "\n\033[1mUsage:\033[0m\n  make \033[36m<target>\033[0m\n" \
		} \
		/^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) } \
		/^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-10s\033[0m  %s\n", $$1, $$2 } \
	' $(MAKEFILE_LIST)
	@echo ""

##@ Setup

init: ## Copy .env.example → .env (edit AIRFLOW_FERNET_KEY before running up)
	cp -n .env.example .env
	@echo "Edit .env and set AIRFLOW_FERNET_KEY, then run: make up"

sync: ## Install/update local venv (required for IDE import resolution)
	uv sync

fernet: ## Generate an Airflow Fernet key to paste into .env
	@python3 -c "import os, base64; print(base64.urlsafe_b64encode(os.urandom(32)).decode())"

##@ Docker

up: ## Start webserver and scheduler (runs airflow-init first)
	docker compose up airflow-init
	docker compose up -d airflow-webserver airflow-scheduler

down: ## Stop all services
	docker compose down

reset: ## Stop all services and delete all volumes (destroys data)
	docker compose down -v

logs: ## Tail logs for all services
	docker compose logs -f

shell: ## Open a bash shell inside the webserver container
	docker compose exec airflow-webserver bash

##@ Extractors

fetch-breweries: ## Run a live extraction from Open Brewery DB (first 50 results)
	uv run python scripts/fetch_breweries.py

##@ Development

fmt: ## Format code with ruff
	uv run ruff format .

lint: ## Lint code with ruff
	uv run ruff check .

test: ## Run tests with pytest
	uv run pytest tests/ -v
