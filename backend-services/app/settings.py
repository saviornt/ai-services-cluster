import os
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """Production-grade settings (snake_case Python vars, UPPERCASE env vars)."""

    # LLM
    ollama_host: str = Field(
        default=os.getenv("OLLAMA_HOST", "http://ollama:11434"),
        description="Ollama server URL",
    )
    ollama_default_model: str = Field(
        default=os.getenv("OLLAMA_DEFAULT_MODEL", "llama3.2"),
        description="Default model name",
    )

    # Databases (external)
    mongodb_uri: str = Field(
        default=os.getenv("MONGODB_URI", "mongodb://mongodb:27017/ai_services"),
        description="MongoDB connection string",
    )
    redis_url: str = Field(
        default=os.getenv("REDIS_URL", "redis://redis:6379/0"),
        description="Redis connection string",
    )

    # Tool & Service URLs
    mcp_tools_url: str = Field(
        default=os.getenv("MCP_TOOLS_URL", "http://mcp-tools:8000"),
        description="MCP Tools server URL",
    )
    comfyui_url: str = Field(
        default=os.getenv("COMFYUI_URL", "http://comfyui:8181"),
        description="ComfyUI server URL",
    )
    piper_url: str = Field(
        default=os.getenv("PIPER_URL", "http://piper-tts:5000"),
        description="Piper TTS server URL",
    )

    # GPU Scheduler - Redis keys (configurable)
    gpu_lock_key: str = Field(
        default=os.getenv("GPU_LOCK_KEY", "gpu:lock"),
        description="Redis key for GPU lock",
    )
    gpu_queue_key: str = Field(
        default=os.getenv("GPU_QUEUE_KEY", "gpu:queue"),
        description="Redis key for GPU queue",
    )
    gpu_lock_timeout: int = Field(
        default=int(os.getenv("GPU_LOCK_TIMEOUT", "300")),
        description="GPU lock TTL in seconds",
    )
    gpu_queue_wait_timeout: int = Field(
        default=int(os.getenv("GPU_QUEUE_WAIT_TIMEOUT", "120")),
        description="Max time to wait in queue",
    )

    # GPU Hardware-Aware Scheduling Thresholds
    min_vram_free: float = Field(
        default=float(os.getenv("MIN_VRAM_FREE", "2.0")),
        description="Minimum free VRAM in GB",
    )
    max_gpu_util: int = Field(
        default=int(os.getenv("MAX_GPU_UTIL", "85")),
        description="Maximum GPU utilization %",
    )
    max_cpu_percent: int = Field(
        default=int(os.getenv("MAX_CPU_PERCENT", "90")),
        description="Maximum CPU utilization %",
    )
    min_system_ram_free: float = Field(
        default=float(os.getenv("MIN_SYSTEM_RAM_FREE", "4.0")),
        description="Minimum free system RAM in GB",
    )

    # App config
    app_host: str = Field(
        default=os.getenv("APP_HOST", "0.0.0.0"), description="Host to bind"
    )
    app_port: int = Field(
        default=int(os.getenv("APP_PORT", "3000")), description="Port to bind"
    )
    log_level: str = Field(
        default=os.getenv("LOG_LEVEL", "INFO"), description="Logging level"
    )
    environment: str = Field(
        default=os.getenv("ENVIRONMENT", "production"), description="Environment name"
    )

    # Future auth
    jwt_secret: Optional[str] = Field(
        default=os.getenv("JWT_SECRET"), description="JWT secret key"
    )
    jwt_algorithm: Optional[str] = Field(
        default=os.getenv("JWT_ALGORITHM", "HS256"), description="JWT algorithm"
    )


# Singleton
settings = Settings()
