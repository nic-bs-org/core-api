.PHONY: dev test lint fmt

dev:
	uvicorn app.main:app --reload --port 8000

test:
	pytest --cov=app --cov-report=term-missing

lint:
	ruff check .
	ruff format --check .
	mypy app

fmt:
	ruff check --fix .
	ruff format .
