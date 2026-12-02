.PHONY: help setup run dev up-infra up down logs shell check test verify
.DEFAULT_GOAL := help

help: ## Show the commands
	@echo "RAG Fundamentals Workshop"
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  %-10s %s\n", $$1, $$2}'

.env:
	@cp env.example .env
	@echo "Made .env. Paste ANTHROPIC_API_KEY and OPENROUTER_API_KEY into it."

setup: .env ## Make .env and install the packages
	@command -v uv >/dev/null 2>&1 || { echo "uv is missing. Install it: https://docs.astral.sh/uv/getting-started/installation/"; exit 1; }
	uv sync

run: ## Open JupyterLab on http://localhost:8888
	uv run jupyter lab --port=8888

dev: setup up-infra run ## Setup, start Qdrant, then open JupyterLab

up-infra: ## Start only Qdrant in Docker
	docker compose up -d qdrant

up: .env ## Start Qdrant and JupyterLab in Docker
	docker compose up -d --build
	@echo "Run 'make logs' to find the JupyterLab link with its token."

down: ## Stop the containers
	docker compose down

logs: ## Follow the container logs
	docker compose logs -f

shell: ## Open a shell in the JupyterLab container
	docker compose exec jupyter /bin/bash

check: ## Run the offline checks on the writing and the code
	uv run python scripts/check.py

test: ## Run the offline tests with fake models
	uv run python -m unittest discover -s tests -v

verify: up-infra ## Run every notebook on real models (costs money)
	uv run python scripts/verify.py
