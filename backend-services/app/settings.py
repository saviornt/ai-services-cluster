import os
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    # LLM
    ollama_host: str = Field(
        default=os.getenv("OLLAMA_HOST", "None"), description="Ollama server URL"
    )

    # Databases (external)
    mongodb_uri: str = Field(
        default=os.getenv("MONGODB_URI", "None"),
        description="MongoDB connection string",
    )
    redis_url: str = Field(
        default=os.getenv("REDIS_URL", "None"), description="Redis connection string"
    )

    # Tool & Service URLs
    mcp_tools_url: str = Field(
        default=os.getenv("MCP_TOOLS_URL", "None"), description="MCP Tools server URL"
    )
    comfyui_url: str = Field(
        default=os.getenv("COMFYUI_URL", "None"), description="ComfyUI server URL"
    )
    piper_url: str = Field(
        default=os.getenv("PIPER_URL", "None"), description="Piper TTS server URL"
    )

    # App config
    log_level: str = Field(default="INFO", description="Logging level")
    environment: str = Field(default="development", description="Environment name")

    # === Future: Authentication / User Settings ===
    jwt_secret: Optional[str] = Field(
        default=os.getenv("JWT_SECRET"), description="JWT secret key for authentication"
    )
    jwt_algorithm: Optional[str] = Field(
        default=os.getenv("JWT_ALGORITHM"),
        description="JWT algorithm for authentication",
    )


# Create a single settings instance
settings = Settings()
