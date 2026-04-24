import logging
from typing import Optional, List

import redis.asyncio as redis
from pymongo import AsyncMongoClient

from app.settings import settings
from app.models import Tool

logger = logging.getLogger("database")

# Global clients
redis_client: Optional[redis.Redis] = None
mongo_client: Optional[AsyncMongoClient] = None
db = None


async def init_database():
    """Initialize async connections to MongoDB and Redis."""
    global redis_client, mongo_client, db

    # Redis (async)
    try:
        redis_client = redis.from_url(settings.redis_url, decode_responses=True)
        redis_client.ping()
        logger.info("Connected to Redis (async)")
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}")
        redis_client = None

    # MongoDB (async)
    try:
        mongo_client = AsyncMongoClient(
            settings.mongodb_uri, serverSelectionTimeoutMS=3000
        )
        await mongo_client.admin.command("ping")
        db = mongo_client["AI-Services"]
        logger.info("Connected to MongoDB (AI-Services) using AsyncMongoClient")
    except Exception as e:
        logger.warning(f"MongoDB connection failed: {e}")
        mongo_client = None
        db = None


async def close_database():
    """Close database connections on shutdown."""
    global redis_client, mongo_client

    if redis_client:
        await redis_client.close()
        logger.info("Redis connection closed")

    if mongo_client:
        await mongo_client.close()
        logger.info("MongoDB connection closed")


def get_redis() -> Optional[redis.Redis]:
    return redis_client


def get_db():
    return db


# ===================================================================
# Tool Management Functions (called by main.py)
# ===================================================================


async def load_tools() -> List[Tool]:
    """Load all tools from the mcp-tools collection on startup."""
    if db is None:
        logger.warning("MongoDB not available - cannot load tools")
        return []
    try:
        tools = []
        async for doc in db["mcp-tools"].find():
            tools.append(Tool(**doc))
        logger.info(f"Loaded {len(tools)} tools from MongoDB")
        return tools
    except Exception as e:
        logger.error(f"Failed to load tools: {e}")
        return []


async def save_tool(tool: Tool) -> bool:
    """Save or update a tool in the mcp-tools collection."""
    if db is None:
        logger.warning("MongoDB not available - tool not persisted")
        return False
    try:
        await db["mcp-tools"].update_one(
            {"name": tool.name}, {"$set": tool.model_dump()}, upsert=True
        )
        return True
    except Exception as e:
        logger.error(f"Failed to save tool '{tool.name}': {e}")
        return False


async def load_tool(tool_name: str):
    """Called when a tool is about to be executed (load resources, etc.)."""
    if db is None:
        logger.warning(f"Cannot load tool '{tool_name}' - MongoDB unavailable")
        return
    try:
        # Future: could load additional metadata, config, or prepare resources
        logger.info(f"Tool '{tool_name}' loaded")
    except Exception as e:
        logger.error(f"Failed to load tool '{tool_name}': {e}")


async def unload_tool(tool_name: str):
    """Called after TTL to clean up the tool."""
    if db is None:
        logger.warning(f"Cannot unload tool '{tool_name}' - MongoDB unavailable")
        return
    try:
        # Future: cleanup resources, caches, GPU locks, etc.
        logger.info(f"Tool '{tool_name}' unloaded")
    except Exception as e:
        logger.error(f"Failed to unload tool '{tool_name}': {e}")
