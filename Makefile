.PHONY: install test lint sast sca run docker-build security

install:
	python -m pip install -r requirements-dev.txt

test:
	pytest -q --cov=app --cov-report=term-missing

lint:
	ruff check .

sast:
	bandit -r app -q -ll

sca:
	pip-audit -r requirements.txt

run:
	python -m uvicorn app.main:app --reload --port 8000

docker-build:
	docker build -t secure-fastapi-devsecops:local .

security: lint test sast sca
