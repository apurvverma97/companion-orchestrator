#!/bin/bash

# Fly.io Complete Deployment Script for Companion Orchestrator
# Single command deployment with status, health check, and logs
# Usage: ./deploy.sh

set -e

APP_NAME="companion-orchestrator-backend"

echo "🚀 Starting complete deployment workflow..."

# Check if flyctl is installed
if ! command -v flyctl &> /dev/null; then
    echo "❌ flyctl is not installed. Please install it first:"
    echo "curl -L https://fly.io/install.sh | sh"
    exit 1
fi

# Check if user is logged in
if ! fly auth whoami &> /dev/null; then
    echo "❌ Not logged in to fly.io. Please run: fly auth login"
    exit 1
fi

echo "✅ Fly.io authentication verified"

# Check current status
echo "📊 Checking current deployment status..."
fly status --app $APP_NAME || echo "⚠️  Status check failed, continuing..."

# Deploy the application
echo "🔄 Deploying application..."
fly deploy --app $APP_NAME

# Wait for deployment to complete
echo "⏳ Waiting for deployment to complete..."
sleep 10

# Check deployment status
echo "📊 Checking deployment status..."
fly status --app $APP_NAME

# Health check
echo "🏥 Performing health check..."
HEALTH_URL="https://$APP_NAME.fly.dev/health"
if curl -f -s "$HEALTH_URL" > /dev/null; then
    echo "✅ Health check passed!"
else
    echo "❌ Health check failed!"
fi

# Show recent logs
echo "📋 Recent deployment logs:"
fly logs --app $APP_NAME --limit 10

echo "🎉 Deployment workflow completed!"
echo "🌐 Your application is available at: https://$APP_NAME.fly.dev"
