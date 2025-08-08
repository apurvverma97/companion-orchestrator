# Companion Orchestrator MVP

A multi-companion AI platform that routes conversations to different AI personalities with memory management.

## 🚀 Quick Demo Setup (2 minutes)

### Option 1: Local Development
```bash
# Clone and setup
git clone <repo>
cd companion-orchestrator

# Install dependencies
pip install -r requirements.txt

# Run the server
python main.py

# Open demo: http://localhost:8000/static/index.html
```

### Option 2: Docker
```bash
# Run with Docker
docker-compose up --build

# Open demo: http://localhost:8000/static/index.html
```

### Option 3: Deploy to Fly.io
```bash
# Install Fly CLI and login
fly auth login

# Deploy
fly deploy

# Your app will be available at: https://companion-orchestrator-demo.fly.dev
```

## 🤖 Available Companions

- **Dr. Emma (Therapist)**: Compassionate emotional support
- **Coach Alex (Life Coach)**: Motivational goal-oriented guidance  
- **Sam (Friend)**: Casual conversational companion

## 🔧 Configuration

### OpenAI Integration
1. Copy `env.example` to `.env`
2. Add your OpenAI API key: `OPENAI_API_KEY=your-key-here`
3. Restart the server

Without an API key, the app uses intelligent mock responses for demo purposes.

## 📋 API Endpoints

- `GET /` - Health check
- `POST /chat` - Send message to companion
- `GET /companions` - List available companions
- `GET /sessions/{session_id}` - Get conversation history
- `GET /users/{user_id}` - Get user profile

## 🏗️ Architecture

### Current MVP
- **FastAPI** application server
- **In-memory** conversation storage
- **Mock/OpenAI** LLM integration
- **Static** HTML/JS frontend

### Production Architecture (Future)
- **Zep** memory backbone
- **Fly Postgres** for metadata
- **Pinecone/Weaviate** for vector embeddings
- **Neo4j Aura** for knowledge graphs
- **Multi-region** deployment

## 🔮 Development Roadmap

### Phase 1 ✅ (Current MVP)
- [x] Basic companion orchestration
- [x] Mock memory system
- [x] OpenAI integration
- [x] Simple web interface

### Phase 2 (Next)
- [ ] Zep memory integration
- [ ] Postgres metadata storage
- [ ] Session persistence

### Phase 3 (Future)
- [ ] Vector database for long-term memory
- [ ] Neo4j knowledge graph
- [ ] Multi-region deployment
- [ ] Advanced companion personalities

## 🧪 Testing the Demo

1. **Try Different Companions**: Switch between therapist, coach, and friend
2. **Test Memory**: Have a conversation, refresh page, start new session
3. **API Testing**: Use the `/chat` endpoint directly
4. **Performance**: Check response times and error handling

## 🚢 Deployment Notes

The app is designed to be stateless and scales horizontally. For production:

- Set `OPENAI_API_KEY` environment variable
- Configure external databases (Postgres, Pinecone, Neo4j)
- Enable multi-region deployment
- Add monitoring and logging

## 📝 Demo Script

1. **Show Multiple Companions**: "Let me show you three different AI personalities..."
2. **Demonstrate Memory**: "Notice how each companion remembers our conversation..."
3. **Switch Contexts**: "Watch how the therapist vs coach responds differently..."
4. **Show Architecture**: "This runs stateless on Fly.io with plans for Zep, Postgres, and vector databases..."

---

**Built for rapid prototyping and demo purposes. Ready for production scaling with managed services integration.**