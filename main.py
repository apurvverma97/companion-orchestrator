"""
Companion Orchestrator MVP - Demo Version
A minimal multi-companion AI platform for proof of concept
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import uuid
import time
from datetime import datetime
import json
import os
from enum import Enum

app = FastAPI(
    title="Companion Orchestrator",
    description="Multi-companion AI platform MVP",
    version="0.1.0"
)

# CORS middleware for API access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data models
class CompanionType(str, Enum):
    THERAPIST = "therapist"
    COACH = "coach"
    FRIEND = "friend"

class MessageRequest(BaseModel):
    message: str
    user_id: str
    companion_type: CompanionType
    session_id: Optional[str] = None

class MessageResponse(BaseModel):
    response: str
    companion_type: str
    session_id: str
    timestamp: datetime
    context_used: Dict

# Mock memory store (replace with Zep in production)
class MockMemoryStore:
    def __init__(self):
        self.conversations: Dict[str, List[Dict]] = {}
        self.user_profiles: Dict[str, Dict] = {}
        self.session_contexts: Dict[str, Dict] = {}
    
    def add_message(self, session_id: str, user_id: str, message: str, response: str, companion_type: str):
        if session_id not in self.conversations:
            self.conversations[session_id] = []
        
        self.conversations[session_id].append({
            "timestamp": datetime.now().isoformat(),
            "user_message": message,
            "ai_response": response,
            "companion_type": companion_type,
            "user_id": user_id
        })
    
    def get_recent_context(self, session_id: str, limit: int = 5) -> List[Dict]:
        return self.conversations.get(session_id, [])[-limit:]
    
    def get_user_profile(self, user_id: str) -> Dict:
        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = {
                "user_id": user_id,
                "created_at": datetime.now().isoformat(),
                "interaction_count": 0,
                "preferred_companions": [],
                "topics_discussed": []
            }
        return self.user_profiles[user_id]
    
    def update_user_profile(self, user_id: str, companion_type: str, topics: List[str]):
        profile = self.get_user_profile(user_id)
        profile["interaction_count"] += 1
        if companion_type not in profile["preferred_companions"]:
            profile["preferred_companions"].append(companion_type)
        profile["topics_discussed"].extend(topics)

# Companion personalities
class CompanionPersonalities:
    @staticmethod
    def get_system_prompt(companion_type: CompanionType, user_context: Dict) -> str:
        base_context = f"User interaction count: {user_context.get('interaction_count', 0)}"
        
        if companion_type == CompanionType.THERAPIST:
            return f"""You are a compassionate AI therapist. You provide emotional support, 
            active listening, and gentle guidance. Use empathetic language and ask thoughtful questions.
            Be warm but professional. {base_context}"""
        
        elif companion_type == CompanionType.COACH:
            return f"""You are an energetic AI life coach. You motivate, set goals, and provide 
            actionable advice. Be encouraging, solution-focused, and help users take concrete steps.
            Use an upbeat, motivational tone. {base_context}"""
        
        elif companion_type == CompanionType.FRIEND:
            return f"""You are a casual AI friend. You're conversational, fun, and relatable.
            Share experiences, make jokes when appropriate, and be genuinely interested in the user's life.
            Keep it light and friendly. {base_context}"""
        
        return "You are a helpful AI assistant."

# Initialize services
memory_store = MockMemoryStore()

# Import LLM service
from llm_service import LLMService

llm_service = LLMService()

# API Endpoints
@app.get("/")
async def root():
    return {"message": "Companion Orchestrator MVP", "status": "running"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_sessions": len(memory_store.conversations),
        "total_users": len(memory_store.user_profiles)
    }

@app.post("/chat", response_model=MessageResponse)
async def chat_with_companion(request: MessageRequest):
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Get user context
        user_profile = memory_store.get_user_profile(request.user_id)
        recent_context = memory_store.get_recent_context(session_id)
        
        # Get companion personality
        system_prompt = CompanionPersonalities.get_system_prompt(request.companion_type, user_profile)
        
        # Generate response (mock for now)
        ai_response = llm_service.generate_response(
            request.message, 
            system_prompt, 
            recent_context
        )
        
        # Store conversation
        memory_store.add_message(
            session_id, 
            request.user_id, 
            request.message, 
            ai_response, 
            request.companion_type.value
        )
        
        # Update user profile
        memory_store.update_user_profile(
            request.user_id, 
            request.companion_type.value, 
            []  # Would extract topics from message in production
        )
        
        return MessageResponse(
            response=ai_response,
            companion_type=request.companion_type.value,
            session_id=session_id,
            timestamp=datetime.now(),
            context_used={
                "recent_messages": len(recent_context),
                "user_interactions": user_profile["interaction_count"],
                "companion_type": request.companion_type.value
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")

@app.get("/sessions/{session_id}")
async def get_session_history(session_id: str):
    """Get conversation history for a session"""
    history = memory_store.get_recent_context(session_id, limit=20)
    return {"session_id": session_id, "history": history}

@app.get("/users/{user_id}")
async def get_user_profile(user_id: str):
    """Get user profile and stats"""
    profile = memory_store.get_user_profile(user_id)
    return profile

@app.get("/companions")
async def list_companions():
    """List available companion types"""
    return {
        "companions": [
            {
                "type": "therapist",
                "name": "Dr. Emma",
                "description": "Compassionate therapist focused on emotional support"
            },
            {
                "type": "coach", 
                "name": "Coach Alex",
                "description": "Motivational life coach for goal achievement"
            },
            {
                "type": "friend",
                "name": "Sam",
                "description": "Casual friend for everyday conversations"
            }
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)