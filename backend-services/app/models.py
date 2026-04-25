from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone

from app.settings import settings


class ChatRequest(BaseModel):
    """Extended with dynamic system prompt and options (no model duplication)."""

    message: str
    session_id: Optional[str] = None
    # TODO: The chat should go into either the default model if none is selected, or the selected model if one is selected.
    model: Optional[str] = Field(default_factory=lambda: settings.ollama_default_model)
    system: Optional[str] = None  # Per-request system prompt
    options: Optional[Dict[str, Any]] = Field(
        default=None, description="Ollama options (temperature, etc.)"
    )


class ChatResponse(BaseModel):
    response: str
    tools_used: List[Dict[str, Any]] = []
    session_id: str
    timestamp: Optional[datetime] = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


# ... (keep existing User models unchanged)
class HealthResponse(BaseModel):
    status: str
    mongo_logging: bool
    redis_connected: bool


# New model endpoints
class ModelCreateRequest(BaseModel):
    name: str
    modelfile: str  # Full Modelfile content (FROM + SYSTEM + PARAMETER + ADAPTER)
