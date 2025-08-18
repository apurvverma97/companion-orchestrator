"""
Companion Orchestrator MVP - Demo Version
A minimal multi-companion AI platform for proof of concept
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import uuid
from datetime import datetime
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

from companion import CompanionType
from auth_service import get_current_active_user, TokenData, supabase_auth

app = FastAPI(
    title="Companion Orchestrator",
    description="Multi-companion AI platform MVP",
    version="0.1.0",
)

# CORS middleware for API access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MessageRequest(BaseModel):
    message: str
    companion_type: CompanionType
    session_id: Optional[str] = None


class MessageResponse(BaseModel):
    response: str
    companion_type: str
    session_id: str
    timestamp: datetime
    context_used: Dict


# Import companion graph service
from chat_service import CompanionGraphManager, PostgresSaver, Connection
import os


# Initialize companion graph manager with PostgreSQL
def create_database_connection():
    """Create a new database connection with proper settings"""
    connection_kwargs = {
        "autocommit": True,
        "prepare_threshold": 0,
        "keepalives_idle": 30,
        "keepalives_interval": 10,
        "keepalives_count": 5,
        "connect_timeout": 10,
        "application_name": "companion-orchestrator",
    }
    
    return Connection.connect(
        os.environ.get(
            "PSQL",
            "postgresql://neondb_owner:npg_xBkwSo7nEPj3@ep-holy-pond-a1n5aevw-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require",
        ),
        **connection_kwargs,
    )

def get_companion_graph_manager():
    """Get or create a companion graph manager with fresh connection"""
    try:
        # Create fresh connection
        psql_conn = create_database_connection()
        checkpointer = PostgresSaver(psql_conn)
        checkpointer.setup()
        return CompanionGraphManager(checkpointer)
    except Exception as e:
        print(f"Error creating database connection: {e}")
        raise

# Initialize the companion graph manager
companion_graph_manager = get_companion_graph_manager()


# API Endpoints
@app.get("/")
async def root():
    return {"message": "Companion Orchestrator MVP", "status": "running"}


@app.get("/health")
async def health_check():
    # Test database connection
    db_status = "unknown"
    try:
        test_manager = get_companion_graph_manager()
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)[:100]}"
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database": db_status,
        "note": "Conversations persisted via LangGraph checkpointer"
    }


@app.post("/chat", response_model=MessageResponse)
async def chat_with_companion(
    request: MessageRequest,
    current_user: TokenData = Depends(get_current_active_user)
):
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())

        # Create fresh connection for each request to avoid connection issues
        fresh_manager = get_companion_graph_manager()
        
        # Use companion graph manager for persistent conversation
        ai_response = fresh_manager.chat_with_companion(
            current_user.user_id, request.message, request.companion_type
        )

        # Get recent context from companion graph for context info
        recent_context = fresh_manager.get_conversation_history(
            current_user.user_id, request.companion_type
        )

        return MessageResponse(
            response=ai_response,
            companion_type=request.companion_type.value,
            session_id=session_id,
            timestamp=datetime.now(),
            context_used={
                "recent_messages": len(recent_context),
                "companion_type": request.companion_type.value,
                "persistent_thread": True,
                "authenticated_user": current_user.email,
                "thread_id": current_user.user_id,
            },
        )

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error processing request: {str(e)}"
        )


@app.get("/sessions/{session_id}")
async def get_session_history(session_id: str):
    """Get conversation history for a session (legacy endpoint)"""
    return {
        "session_id": session_id, 
        "note": "This endpoint is deprecated. Use companion-specific endpoints instead.",
        "history": []
    }


@app.get("/users/{user_id}/conversations/{companion_type}")
async def get_user_companion_history(
    user_id: str, 
    companion_type: str,
    current_user: TokenData = Depends(get_current_active_user)
):
    """Get conversation history for a user with a specific companion (new persistent endpoint)"""
    try:
        companion_enum = CompanionType(companion_type)
        
        # Add retry logic for database connection issues
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Create fresh connection for each request to avoid connection issues
                fresh_manager = get_companion_graph_manager()
                history = fresh_manager.get_conversation_history(
                    user_id, companion_enum
                )
                break
            except Exception as db_error:
                if ("SSL connection has been closed" in str(db_error) or 
                    "connection is closed" in str(db_error)) and attempt < max_retries - 1:
                    # Wait a bit before retrying
                    import asyncio
                    await asyncio.sleep(1.0 * (attempt + 1))  # Exponential backoff
                    continue
                else:
                    raise db_error

        # Convert LangChain messages to simple format for API response
        formatted_history = []
        for message in history:
            if hasattr(message, "content"):
                formatted_history.append(
                    {
                        "type": (
                            "ai"
                            if hasattr(message, "type") and message.type == "ai"
                            else "human"
                        ),
                        "content": message.content,
                        "timestamp": datetime.now().isoformat(),  # Would need to extract from message metadata in production
                    }
                )

        return {
            "user_id": user_id,
            "companion_type": companion_type,
            "history": formatted_history,
            "total_messages": len(formatted_history),
        }
    except ValueError:
        raise HTTPException(
            status_code=400, detail=f"Invalid companion type: {companion_type}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error retrieving history: {str(e)}"
        )


@app.get("/users/{user_id}/conversations")
async def get_all_user_conversations(
    user_id: str,
    current_user: TokenData = Depends(get_current_active_user)
):
    """Get all conversation histories for a user across all companions"""
    try:
        # Add retry logic for database connection issues
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Create fresh connection for each request to avoid connection issues
                fresh_manager = get_companion_graph_manager()
                all_histories = fresh_manager.get_all_companion_histories(user_id)
                break
            except Exception as db_error:
                if ("SSL connection has been closed" in str(db_error) or 
                    "connection is closed" in str(db_error)) and attempt < max_retries - 1:
                    # Wait a bit before retrying
                    import asyncio
                    await asyncio.sleep(1.0 * (attempt + 1))  # Exponential backoff
                    continue
                else:
                    raise db_error

        result = {}
        for companion_type, history in all_histories.items():
            formatted_history = []
            for message in history:
                if hasattr(message, "content"):
                    formatted_history.append(
                        {
                            "type": (
                                "ai"
                                if hasattr(message, "type") and message.type == "ai"
                                else "human"
                            ),
                            "content": message.content,
                            "timestamp": datetime.now().isoformat(),
                        }
                    )

            result[companion_type.value] = {
                "history": formatted_history,
                "total_messages": len(formatted_history),
            }

        return {"user_id": user_id, "conversations": result}
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error retrieving conversations: {str(e)}"
        )


@app.get("/users/{user_id}")
async def get_user_profile(
    user_id: str,
    current_user: TokenData = Depends(get_current_active_user)
):
    """Get user profile from Supabase users table"""
    # Get user from Supabase users table
    user = supabase_auth.get_user_by_id(user_id)
    if user:
        return {
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
            "last_logged_in": user.last_logged_in,
            "created_at": user.created_at,
            "updated_at": user.updated_at
        }
    else:
        raise HTTPException(status_code=404, detail="User not found")




class SignupRequest(BaseModel):
    email: str
    password: str
    username: str

@app.post("/auth/signup")
async def signup_user(request: SignupRequest):
    """Sign up a new user with Supabase"""
    user_id = supabase_auth.create_user(request.email, request.password, request.username)
    if user_id:
        return {"message": "User created successfully", "user_id": user_id}
    else:
        raise HTTPException(status_code=400, detail="Failed to create user")

class SigninRequest(BaseModel):
    email: str
    password: str

@app.post("/auth/signin")
async def signin_user(request: SigninRequest):
    """Sign in user with Supabase"""
    session_data = supabase_auth.sign_in(request.email, request.password)
    if session_data:
        return {
            "message": "Signed in successfully",
            "access_token": session_data["access_token"],
            "refresh_token": session_data["refresh_token"],
            "expires_at": session_data["expires_at"]
        }
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")

class RefreshRequest(BaseModel):
    refresh_token: str

@app.post("/auth/refresh")
async def refresh_access_token(request: RefreshRequest):
    """Refresh access token"""
    session_data = supabase_auth.refresh_token(request.refresh_token)
    if session_data:
        return {
            "access_token": session_data["access_token"],
            "refresh_token": session_data["refresh_token"],
            "expires_at": session_data["expires_at"]
        }
    else:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

@app.get("/auth/me")
async def get_current_user_info(current_user: TokenData = Depends(get_current_active_user)):
    """Get current user information from Supabase"""
    # Get additional user data from Supabase
    supabase_user = supabase_auth.get_user_by_id(current_user.user_id)
    
    return {
        "user_id": current_user.user_id,
        "email": current_user.email,
        "role": current_user.role,
        "permissions": current_user.permissions,
        "created_at": supabase_user.created_at if supabase_user else None,
        "updated_at": supabase_user.updated_at if supabase_user else None
    }

@app.get("/companions")
async def list_companions():
    """List available companion types"""
    companion_descriptions = {
        "therapist": {
            "name": "Dr. Emma",
            "description": "Compassionate therapist focused on emotional support",
        },
        "coach": {
            "name": "Coach Alex",
            "description": "Motivational life coach for goal achievement",
        },
        "friend": {
            "name": "Sam",
            "description": "Casual friend for everyday conversations",
        },
        "wife": {
            "name": "Sophia",
            "description": "Empathetic wife companion for relationship support",
        },
        "guru": {
            "name": "Master Zen",
            "description": "Spiritual guru for wisdom and guidance",
        },
    }

    companions = []
    for companion_type in CompanionType:
        desc = companion_descriptions.get(
            companion_type.value,
            {
                "name": companion_type.value.title(),
                "description": f"{companion_type.value.title()} companion",
            },
        )
        companions.append(
            {
                "type": companion_type.value,
                "name": desc["name"],
                "description": desc["description"],
            }
        )

    return {"companions": companions}


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup database connections on shutdown"""
    if "psql_conn" in locals():
        psql_conn.close()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
