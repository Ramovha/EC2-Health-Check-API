# Makefile for common development tasks

.PHONY: help install dev-install test coverage lint format clean run

help:
	@echo "Nymbis API Development Tasks"
	@echo "==============================="
	@echo "make install        - Install production dependencies"
	@echo "make dev-install    - Install development dependencies"
	@echo "make test           - Run all tests"
	@echo "make coverage       - Run tests with coverage report"
	@echo "make lint           - Check code style with flake8"
	@echo "make format         - Format code with black (if available)"
	@echo "make clean          - Remove build artifacts and cache"
	@echo "make run            - Run the API server locally"

install:
	pip install -r requirements.txt

dev-install:
	pip install -r requirements.txt
	pip install flake8 black

test:
	pytest -v

coverage:
	pytest --cov=app --cov-report=term-missing --cov-report=html

lint:
	flake8 app tests --max-line-length=79

format:
	black app tests --line-length=79

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache .coverage htmlcov build dist *.egg-info

run:
	python app/main.py
