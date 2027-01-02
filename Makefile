APP := lighthouse
PKG := lighthouse
PORT := 18302
PYTHON ?= python3

.PHONY: install dev test lint format migrate infra-up infra-down clean

install:
	$(PYTHON) -m pip install -r requirements.txt

dev:
	APP_ENV=dev $(PYTHON) -m $(PKG).launcher.main

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check .

format:
	$(PYTHON) -m ruff format .

migrate:
	$(PYTHON) -m alembic upgrade head

infra-up:
	docker compose -f deploy/docker-compose.yml up -d

infra-down:
	docker compose -f deploy/docker-compose.yml down

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cache .mypy_cache build dist *.egg-info
