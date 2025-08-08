# Deployment Guide

## 🚀 Quick Deploy to Fly.io

### Prerequisites
```bash
# Install Fly CLI
curl -L https://fly.io/install.sh | sh

# Login to Fly.io
fly auth login
```

### Deploy Steps
```bash
# 1. Clone the repo
git clone <your-repo>
cd companion-orchestrator

# 2. Create Fly app
fly launch --no-deploy

# 3. Set environment variables (optional - for OpenAI integration)
fly secrets set OPENAI_API_KEY=your-api-key-here

# 4. Deploy
fly deploy

# 5. Open your app
fly open
```

### Alternative: Docker Deploy
```bash
# Build and run locally
docker-compose up --build

# Test at: http://localhost:8000/static/index.html
```

## ⚡ Demo Ready in 2 Minutes

1. **Local Test**: `python main.py` → Open `http://localhost:8000/static/index.html`
2. **Fly Deploy**: `fly launch` → `fly deploy` → Live demo URL
3. **Show Features**: Switch companions, test conversations, demonstrate memory

## 🎯 Demo Script

### Introduction (30 seconds)
"This is a multi-companion AI platform that routes conversations to different AI personalities - a therapist, life coach, and casual friend. Each has distinct behaviors and memory."

### Live Demo (2 minutes)
1. **Show Interface**: "Three companion types with different personalities"
2. **Test Therapist**: Send anxious message → Show empathetic response
3. **Switch to Coach**: Same topic → Show motivational response  
4. **Switch to Friend**: Show casual, friendly response
5. **Demonstrate Memory**: Continue conversation, show context retention

### Architecture Overview (1 minute)
"Built on FastAPI, currently using mock memory for demo. Production architecture includes Zep for memory backbone, Fly Postgres for metadata, Pinecone for vector embeddings, and Neo4j for knowledge graphs - all deployable to multiple Fly.io regions."

## 🔧 Configuration

### Environment Variables
```bash
# Required for OpenAI integration
OPENAI_API_KEY=your-key-here

# Optional
APP_ENV=production
DEBUG=false
```

### Fly.io Secrets
```bash
fly secrets set OPENAI_API_KEY=your-key
fly secrets set APP_ENV=production
```

## 📊 Production Ready Features

- ✅ **Stateless Design**: Scales horizontally
- ✅ **Health Checks**: Built-in monitoring endpoints
- ✅ **CORS Enabled**: Frontend integration ready
- ✅ **Docker Support**: Containerized deployment
- ✅ **Fly.io Optimized**: Multi-region deployment ready

## 🔮 Next Steps (Post-Demo)

1. **Zep Integration**: Replace mock memory with Zep
2. **Database Setup**: Add Postgres for persistence  
3. **Vector Search**: Integrate Pinecone/Weaviate
4. **Knowledge Graph**: Add Neo4j for relationships
5. **Multi-Region**: Deploy across Fly regions

---

**Demo URL**: https://your-app.fly.dev
**API Docs**: https://your-app.fly.dev/docs
**Health Check**: https://your-app.fly.dev/health