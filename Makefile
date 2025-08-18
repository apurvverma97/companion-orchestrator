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
	@echo "  deploy         - Deploy to Fly.io"
	@echo "  deploy-status  - Check deployment status"
	@echo "  deploy-logs    - Follow deployment logs"
	@echo "  deploy-secrets - Show commands to set deployment secrets"
	@echo "  deploy-full    - Full deployment workflow (secrets + deploy + status)"
	@echo "  deploy-all     - Single command: deploy + status + health check + logs"
	@echo "  deploy-health  - Check application health"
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

deploy-status:
	fly status

deploy-logs:
	fly logs --follow

deploy-secrets:
	@echo "Setting up deployment secrets..."
	@echo "Please run the following commands manually:"
	@echo "fly secrets set SUPABASE_URL=\"your_supabase_url\""
	@echo "fly secrets set SUPABASE_ANON_KEY=\"your_supabase_anon_key\""
	@echo "fly secrets set SUPABASE_SERVICE_KEY=\"your_supabase_service_key\""
	@echo "fly secrets set JWT_SECRET=\"your_jwt_secret\""
	@echo "fly secrets set OPENAI_API_KEY=\"your_openai_key\""
	@echo "fly secrets set PSQL=\"your_postgresql_connection_string\""
	@echo "fly secrets set ENVIRONMENT=\"production\""
	@echo "fly secrets set CORS_ORIGINS=\"your_frontend_urls\""

deploy-full: deploy-secrets deploy deploy-status
	@echo "Full deployment completed!"

deploy-health:
	curl -f https://companion-orchestrator-backend.fly.dev/health || echo "Health check failed"

# Single command for complete deployment workflow
deploy-all:
	@echo "🚀 Starting complete deployment workflow..."
	@echo "📊 Checking current status..."
	@fly status || echo "⚠️  Status check failed, continuing..."
	@echo "🔄 Deploying application..."
	@fly deploy
	@echo "⏳ Waiting for deployment to complete..."
	@sleep 10
	@echo "📊 Checking deployment status..."
	@fly status
	@echo "🏥 Performing health check..."
	@curl -f -s https://companion-orchestrator-backend.fly.dev/health > /dev/null && echo "✅ Health check passed!" || echo "❌ Health check failed!"
	@echo "📋 Recent deployment logs:"
	@fly logs --limit 10
	@echo "🎉 Deployment workflow completed!"
	@echo "🌐 Your application is available at: https://companion-orchestrator-backend.fly.dev"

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
