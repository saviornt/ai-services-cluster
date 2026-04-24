from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID, uuid4


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    model: Optional[str] = "llama3"


class ChatResponse(BaseModel):
    response: str
    tools_used: List[Dict[str, Any]] = []
    session_id: str
    timestamp: Optional[datetime] = None


class HealthResponse(BaseModel):
    status: str
    mongo_logging: bool
    redis_connected: bool


class ErrorLog(BaseModel):
    timestamp: datetime
    level: str
    message: str
    traceback: Optional[str] = None
    context: Dict[str, Any] = {}


# === User Model ===
class User(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password_hash: str  # Store hashed password only
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    is_active: bool = True
    roles: List[str] = ["user"]


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)


class UserResponse(BaseModel):
    id: UUID
    username: str
    email: EmailStr
    created_at: datetime
    is_active: bool
    roles: List[str]
