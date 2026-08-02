.PHONY: up down logs install health ask demo mcp eval eval-all fmt

up:
	docker compose up -d
	@echo "Waiting for Postgres..."
	@sleep 3
	@$(MAKE) health

down:
	docker compose down

logs:
	docker compose logs -f postgres

install:
	python3 -m venv .venv
	.venv/bin/pip install -U pip
	.venv/bin/pip install -e ".[dev]"
	cp -n .env.example .env || true
	@echo "Run: source .venv/bin/activate"

health:
	.venv/bin/toolforge health || toolforge health

ask:
	.venv/bin/toolforge ask "$(Q)" || toolforge ask "$(Q)"

demo:
	.venv/bin/toolforge demo || toolforge demo

mcp:
	.venv/bin/toolforge mcp || toolforge mcp

eval:
	.venv/bin/toolforge eval --suite $(or $(S),week1_capability) || toolforge eval --suite $(or $(S),week1_capability)

eval-all:
	.venv/bin/toolforge eval --suite week1_regression
	.venv/bin/toolforge eval --suite week1_capability

fmt:
	.venv/bin/ruff check --fix src || true
