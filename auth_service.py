"""
Supabase Authentication Module
Secure JWT validation and basic user management with Supabase Auth
"""

import os
from typing import Optional, Dict, Any
from dotenv.main import logger
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import create_client, Client

from pydantic import BaseModel
import json
from dotenv import load_dotenv
import logging

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_KEY")  # Changed to match .env file



# Token bearer scheme
security = HTTPBearer()

class User(BaseModel):
    """Basic user model"""
    id: str
    user_id: str
    username: Optional[str] = None
    email: Optional[str] = None
    last_logged_in: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

class TokenData(BaseModel):
    """Token data model"""
    user_id: str
    email: Optional[str] = None
    role: str = "authenticated"
    permissions: list = []

class SupabaseAuth:
    """Supabase authentication handler"""
    
    def __init__(self):
        if not SUPABASE_URL or not SUPABASE_ANON_KEY:
            raise ValueError("SUPABASE_URL and SUPABASE_ANON_KEY must be set")
        
        self.supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        self.admin_supabase: Client = create_client(
            SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY
        )
    
    def verify_jwt_token(self, token: str) -> TokenData:
        """Verify JWT token with Supabase"""
        try:
            # Verify token with Supabase
            user = self.supabase.auth.get_user(token)
            
            if not user or not user.user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            
            # Extract user data
            user_data = user.user
            
            # Get user permissions from app_metadata or user_metadata
            permissions = self._get_user_permissions(user_data)
            
            return TokenData(
                user_id=user_data.id,
                email=user_data.email,
                role=user_data.role,
                permissions=permissions,
            )
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Token verification failed: {str(e)}",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    def _get_user_permissions(self, user_data) -> list:
        """Extract user permissions from metadata"""
        permissions = []
        
        # Check app_metadata for permissions
        if user_data.app_metadata:
            app_perms = user_data.app_metadata.get("permissions", [])
            if isinstance(app_perms, list):
                permissions.extend(app_perms)
        
        # Check user_metadata for permissions
        if user_data.user_metadata:
            user_perms = user_data.user_metadata.get("permissions", [])
            if isinstance(user_perms, list):
                permissions.extend(user_perms)
        
        # Default permissions for authenticated users
        if not permissions:
            permissions = ["chat", "read_history", "write_history"]
        
        return list(set(permissions))  # Remove duplicates
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID from users table"""
        try:
            # Query the users table using admin client to bypass RLS
            response = self.admin_supabase.table("users").select("*").eq("user_id", user_id).execute()
            
            if response.data and len(response.data) > 0:
                user_data = response.data[0]
                return User(**user_data)
        except Exception:
            pass
        return None
    
    def get_or_create_user(self, user_id: str, email: str = None, username: str = None) -> Optional[User]:
        """Get or create user in users table"""
        try:
            # Try to get existing user
            user = self.get_user_by_id(user_id)
            if user:
                return user
            
            # Create new user using admin client to bypass RLS
            user_data = {
                "user_id": user_id,
                "email": email,
                "username": username
            }
            
            response = self.admin_supabase.table("users").insert(user_data).execute()
            
            if response.data and len(response.data) > 0:
                return User(**response.data[0])
        except Exception as e:
            logger.error(f"Error creating user in database: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Error creating user in database: {str(e)}")

        return None
    
    def update_last_logged_in(self, user_id: str) -> bool:
        """Update user's last logged in timestamp"""
        try:
            # Update last_logged_in timestamp
            response = self.supabase.table("users").update({
                "last_logged_in": "now()"
            }).eq("user_id", user_id).execute()
            
            return len(response.data) > 0
        except Exception:
            return False
    
    def create_user(self, email: str, password: str, username: str = None) -> Optional[str]:
        """Create a new user in Supabase Auth and users table"""
        try:
            # Create user in Supabase Auth
            response = self.supabase.auth.sign_up({
                "email": email,
                "password": password,
                "options": {
                    "data": {"username": username} if username else {}
                }
            })
            
            if response.user:
                user_id = response.user.id
                
                # Create user record in database and check if successful
                db_user = self.get_or_create_user(user_id, email, username)
                if not db_user:
                    logger.error(f"Failed to create user record in database for user_id: {user_id}")
                    raise HTTPException(status_code=500, detail="Failed to create user record in database")
                
                logger.info(f"Successfully created user in both Auth and database: {user_id}")
                return user_id
        except Exception as e:
            logger.error(f"Error creating user: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")
        return None
    
    def sign_in(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        """Sign in user and return session data"""
        try:
            response = self.supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            
            if response.user and response.session:
                user_id = response.user.id
                
                # Update last logged in
                self.update_last_logged_in(user_id)
                
                return {
                    "user_id": user_id,
                    "access_token": response.session.access_token,
                    "refresh_token": response.session.refresh_token,
                    "expires_at": response.session.expires_at,
                }
        except Exception as e:
            logger.error(f"Error signing in user {email}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Error signing in user: {str(e)}")
        return None
    
    def refresh_token(self, refresh_token: str) -> Optional[Dict[str, Any]]:
        """Refresh access token"""
        try:
            response = self.supabase.auth.refresh_session(refresh_token)
            
            if response.session:
                return {
                    "access_token": response.session.access_token,
                    "refresh_token": response.session.refresh_token,
                    "expires_at": response.session.expires_at,
                }
        except Exception as e:
            logger.error(f"Error refreshing token: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Error refreshing token: {str(e)}")
        return None

# Global Supabase auth instance
supabase_auth = SupabaseAuth()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> TokenData:
    """Get current user from Supabase JWT token"""
    token = credentials.credentials
    return supabase_auth.verify_jwt_token(token)

def get_current_active_user(
    current_user: TokenData = Depends(get_current_user),
) -> TokenData:
    """Get current active user"""
    if not current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_user

def require_permission(required_permission: str):
    """Decorator to require specific permission"""
    
    def permission_checker(current_user: TokenData = Depends(get_current_active_user)):
        if required_permission not in current_user.permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {required_permission} required",
            )
        return current_user
    
    return permission_checker

def require_role(required_role: str):
    """Decorator to require specific role"""
    
    def role_checker(current_user: TokenData = Depends(get_current_active_user)):
        if current_user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role denied: {required_role} required",
            )
        return current_user
    
    return role_checker


