#!/bin/bash

echo "🚀 Starting Companion Orchestrator Demo"
echo "======================================="

# Check if running locally or in production
if [[ "$FLY_APP_NAME" ]]; then
    echo "🌍 Running in production on Fly.io"
    exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
else
    echo "💻 Running locally"
    echo ""
    echo "🔧 Setup Instructions:"
    echo "1. Copy env.example to .env"
    echo "2. Add your OpenAI API key (optional for demo)"
    echo "3. Open http://localhost:8000/static/index.html"
    echo ""
    echo "📋 Available endpoints:"
    echo "- Demo UI: http://localhost:8000/static/index.html"
    echo "- API Docs: http://localhost:8000/docs"
    echo "- Health: http://localhost:8000/health"
    echo ""
    
    exec uvicorn main:app --host 0.0.0.0 --port 8000 --reload
fi