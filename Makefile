.PHONY: help install dev run docker-build docker-up docker-down docker-logs test clean format lint

help:
	@echo "Vehicle Marketplace - Make Commands"
	@echo ""
	@echo "Development:"
	@echo "  make install       - Install dependencies"
	@echo "  make dev          - Run development server"
	@echo "  make run          - Run production server"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build - Build Docker images"
	@echo "  make docker-up    - Start Docker containers"
	@echo "  make docker-down  - Stop Docker containers"
	@echo "  make docker-logs  - View Docker logs"
	@echo ""
	@echo "Code Quality:"
	@echo "  make format       - Format code with black"
	@echo "  make lint         - Run linting checks"
	@echo "  make test         - Run tests"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean        - Remove cache and logs"

install:
	pip install -r requirements.txt

dev:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

run:
	python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d
	@echo "API running at http://localhost:8000"
	@echo "API Docs at http://localhost:8000/api/v1/docs"
	@echo "Mongo Express at http://localhost:8081 (username: admin, password: admin123)"

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f api

docker-restart:
	docker-compose restart api

format:
	black app/

lint:
	flake8 app/ --max-line-length=100 --extend-ignore=E203,W503
	mypy app/ --ignore-missing-imports

test:
	pytest tests/ -v

test-cov:
	pytest tests/ --cov=app --cov-report=html

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf htmlcov/ .coverage logs/*.log

env-example:
	cp .env.example .env
	@echo ".env file created. Please update with your configuration."

