VENV := .venv/bin

.PHONY: setup dev test lint format typecheck feature

setup:
	python3 -m venv .venv
	$(VENV)/pip install --upgrade pip
	$(VENV)/pip install -r requirements-dev.txt

dev:
	$(VENV)/uvicorn app.main:app --reload

test:
	$(VENV)/pytest

lint:
	$(VENV)/ruff check .
	$(VENV)/ruff format --check .

format:
	$(VENV)/ruff check --fix .
	$(VENV)/ruff format .

typecheck:
	$(VENV)/mypy app

feature:
	$(VENV)/python -m scripts.new_feature $(name)
