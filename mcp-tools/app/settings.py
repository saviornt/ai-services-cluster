import os
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # Databases (external)
    mongodb_uri: str = Field(
        default=os.getenv("MONGODB_URI", "None"),
        description="MongoDB connection string",
    )
    redis_url: str = Field(
        default=os.getenv("REDIS_URL", "None"), description="Redis connection string"
    )
    port: str = Field(
        default=os.getenv("MCP_TOOLS_PORT", "0000"),
        description="Port to run the MCP Tools server on",
    )
    log_level: str = Field(
        default=os.getenv("LOG_LEVEL", "INFO"), description="Logging level"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()
