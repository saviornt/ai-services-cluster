import logging
from typing import Optional
import redis.asyncio as redis
from pymongo import AsyncMongoClient
from app.settings import settings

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
