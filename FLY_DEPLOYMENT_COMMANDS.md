# Fly.io Deployment Commands

## Prerequisites
- Install flyctl: `curl -L https://fly.io/install.sh | sh`
- Login to fly.io: `fly auth login`

## 1. Check Current Deployment Status
```bash
# Check if app exists and get current status
fly status

# List all apps
fly apps list

# Check current deployment
fly deployments list
```

## 2. Set Environment Variables
```bash
# Set Supabase configuration
fly secrets set SUPABASE_URL="your_supabase_project_url"
fly secrets set SUPABASE_ANON_KEY="your_supabase_anon_key"
fly secrets set SUPABASE_SERVICE_KEY="your_supabase_service_key"

# Set JWT configuration
fly secrets set JWT_SECRET="your_jwt_secret_key_here"

# Set OpenAI configuration
fly secrets set OPENAI_API_KEY="your_openai_api_key_here"

# Set database configuration
fly secrets set PSQL="postgresql://neondb_owner:npg_xBkwSo7nEPj3@ep-holy-pond-a1n5aevw-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

# Set environment
fly secrets set ENVIRONMENT="production"

# Set CORS origins (add your frontend URLs)
fly secrets set CORS_ORIGINS="https://your-frontend-domain.com,http://localhost:3000"
```

## 3. Deploy the Application
```bash
# Deploy the application
fly deploy

# Deploy with specific image
fly deploy --image your-registry/companion-orchestrator:latest

# Deploy with remote build
fly deploy --remote-only

# Deploy with local build
fly deploy --local-only
```

## 4. Monitor Deployment
```bash
# Watch deployment logs
fly logs

# Follow logs in real-time
fly logs --follow

# Check specific app logs
fly logs --app companion-orchestrator-backend

# Check deployment status
fly status
```

## 5. Scale and Manage
```bash
# Scale the application
fly scale count 1

# Scale with specific resources
fly scale memory 512
fly scale cpu 1

# Restart the application
fly restart

# Stop the application
fly stop

# Start the application
fly start
```

## 6. Database and Storage
```bash
# Create a PostgreSQL database (if needed)
fly postgres create

# Attach existing database
fly postgres attach your-database-name

# Check database status
fly postgres status
```

## 7. Health Checks and Monitoring
```bash
# Check application health
curl https://companion-orchestrator-backend.fly.dev/health

# Monitor application metrics
fly dashboard

# Check application status
fly status
```

## 8. Troubleshooting
```bash
# SSH into the running instance
fly ssh console

# Check application logs
fly logs --app companion-orchestrator-backend

# View recent deployments
fly deployments list

# Rollback to previous deployment
fly deploy --image-label v1.0.0
```

## 9. Complete Deployment Workflow
```bash
# 1. Ensure you're in the project directory
cd /path/to/companion-orchestrator

# 2. Check current status
fly status

# 3. Set all required secrets
fly secrets set SUPABASE_URL="your_supabase_url"
fly secrets set SUPABASE_ANON_KEY="your_supabase_anon_key"
fly secrets set SUPABASE_SERVICE_KEY="your_supabase_service_key"
fly secrets set JWT_SECRET="your_jwt_secret"
fly secrets set OPENAI_API_KEY="your_openai_key"
fly secrets set PSQL="your_postgresql_connection_string"
fly secrets set ENVIRONMENT="production"
fly secrets set CORS_ORIGINS="your_frontend_urls"

# 4. Deploy the application
fly deploy

# 5. Monitor the deployment
fly logs --follow

# 6. Verify deployment
curl https://companion-orchestrator-backend.fly.dev/health
```

## 10. Environment-Specific Deployments
```bash
# Deploy to staging
fly deploy --config fly.staging.toml

# Deploy to production
fly deploy --config fly.production.toml

# Deploy with specific environment variables
fly deploy --env ENVIRONMENT=production
```

## Important Notes:
1. **Environment Variables**: Make sure all required environment variables are set as secrets
2. **Database**: Ensure your PostgreSQL database is accessible from fly.io
3. **CORS**: Update CORS_ORIGINS to include your frontend domain
4. **Health Check**: The application includes a health check endpoint at `/health`
5. **Logs**: Monitor logs during deployment to catch any issues
6. **Rollback**: Keep track of deployment versions for easy rollback if needed

## Quick Deploy Command (After setting secrets):
```bash
# Option 1: Using Makefile (recommended)
make deploy-all

# Option 2: Using deployment script
chmod +x deploy.sh && ./deploy.sh

# Option 3: Manual single command
fly deploy && sleep 10 && fly status && curl -f https://companion-orchestrator-backend.fly.dev/health && fly logs --limit 10
```
