# Companion Orchestrator Makefile
# Simple commands for development and deployment

.PHONY: help install run test clean docker-build docker-run deploy

# Default target
help:
	@echo "Companion Orchestrator - Available Commands:"
	@echo ""
	@echo "Setup:"
	@echo "  install     - Install Python dependencies"
	@echo "  setup       - Setup virtual environment and install dependencies"
	@echo ""
	@echo "Development:"
	@echo "  run         - Run the FastAPI server locally"
	@echo "  run-chat    - Run the interactive chat service"
	@echo "  dev         - Run in development mode with auto-reload"
	@echo ""
	@echo "Testing:"
	@echo "  test        - Run all tests"
	@echo "  test-cov    - Run tests with coverage"
	@echo ""
	@echo "Docker:"
	@echo "  docker-build - Build Docker image"
	@echo "  docker-run   - Run with Docker Compose"
	@echo "  docker-stop  - Stop Docker containers"
	@echo ""
	@echo "Deployment:"
	@echo "  deploy      - Deploy to Fly.io"
	@echo ""
	@echo "Utilities:"
	@echo "  clean       - Clean up cache and temporary files"
	@echo "  format      - Format code with black"
	@echo "  lint        - Lint code with flake8"

# Setup commands
install:
	pip install -r requirements.txt

setup:
	python -m venv venv
	@echo "Virtual environment created. Activate it with:"
	@echo "source venv/bin/activate  # On Unix/macOS"
	@echo "venv\\Scripts\\activate     # On Windows"
	@echo ""
	@echo "Then run: make install"

# Development commands
run:
	python main.py

run-chat:
	python chat_service.py

dev:
	uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Testing commands
test:
	python -m pytest tests/ -v

test-cov:
	python -m pytest tests/ --cov=. --cov-report=html

# Docker commands
docker-build:
	docker build -t companion-orchestrator .

docker-run:
	docker-compose up --build

docker-stop:
	docker-compose down

# Deployment commands
deploy:
	fly deploy

# Utility commands
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	@echo "Cleaned up cache and temporary files"

format:
	black .

lint:
	flake8 .

# Quick start for new developers
quickstart: setup install
	@echo ""
	@echo "🎉 Setup complete! To get started:"
	@echo "1. Activate virtual environment: source venv/bin/activate"
	@echo "2. Copy env.example to .env and configure your environment variables:"
	@echo "   cp env.example .env"
	@echo "3. Set up Supabase authentication:"
	@echo "   - Create a Supabase project at https://supabase.com"
	@echo "   - Get your project URL and API keys"
	@echo "   - Update .env with your Supabase credentials"
	@echo "4. Set your OpenAI API key in .env"
	@echo "5. Run the server: make run"
	@echo "6. Open: http://localhost:8000"
	@echo "7. Test with Postman collection: Companion_Orchestrator_API.postman_collection.json"
	@echo ""
	@echo "🔐 For production:"
	@echo "- Set ENVIRONMENT=production in .env"
	@echo "- Use strong JWT_SECRET"
	@echo "- Configure proper CORS_ORIGINS"
