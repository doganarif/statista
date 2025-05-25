.PHONY: help install run clean test format lint

help:
	@echo "Available commands:"
	@echo "  make install     - Install dependencies"
	@echo "  make run        - Run the application"
	@echo "  make test       - Run tests"
	@echo "  make clean      - Clean cache files"
	@echo "  make format     - Format code with black"
	@echo "  make lint       - Run linting checks"

install:
	pip install -r requirements.txt
	pip install black flake8 pytest

run:
	python -m src.main

test:
	pytest tests/

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name ".DS_Store" -delete

format:
	black src/ tests/ usage.py

lint:
	flake8 src/ tests/ --max-line-length=100 --ignore=E203,W503
