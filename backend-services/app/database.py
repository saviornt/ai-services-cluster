import logging
from typing import Optional, List, Dict, Any, cast

import redis.asyncio as redis
from pymongo import AsyncMongoClient
from pymongo.errors import PyMongoError

from app.settings import settings

logger = logging.getLogger("database")

# Global manager instances
mongo_manager: Optional["MongoManager"] = None
redis_manager: Optional["RedisManager"] = None
cache_manager: Optional["CacheManager"] = None


class MongoManager:
    """Low-level MongoDB manager - collections + documents CRUD."""

    def __init__(self):
        self.client: Optional[AsyncMongoClient] = None
        self.db = None

    async def init(self):
        try:
            self.client = AsyncMongoClient(
                settings.mongodb_uri, serverSelectionTimeoutMS=5000
            )
            await self.client.admin.command("ping")
            self.db = self.client["ai_services"]
            logger.info("MongoManager initialized")
        except Exception as e:
            logger.warning(f"MongoManager init failed: {e}")
            self.client = None
            self.db = None

    async def close(self):
        if self.client:
            await self.client.close()
            logger.info("MongoManager closed")

    async def mongo_health(self) -> Dict[str, Any]:
        if self.client is None or self.db is None:
            return {"status": "unhealthy", "error": "not_connected"}
        try:
            await self.client.admin.command("ping")
            return {"status": "healthy", "database": "ai_services"}
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}

    async def mongo_status(self) -> Dict[str, Any]:
        if self.db is None:
            return {"status": "unhealthy"}
        try:
            stats = await self.db.command("dbStats")
            return {
                "status": "healthy",
                "collections": stats.get("collections", 0),
                "objects": stats.get("objects", 0),
                "data_size_mb": round(stats.get("dataSize", 0) / 1024**2, 2),
            }
        except Exception as e:
            return {"status": "error", "detail": str(e)}

    async def create_collection(self, name: str) -> bool:
        if self.db is None:
            return False
        try:
            await self.db.create_collection(name)
            logger.info(f"Collection created: {name}")
            return True
        except Exception:
            return False

    async def list_collections(self) -> List[str]:
        if self.db is None:
            return []
        return await self.db.list_collection_names()

    async def drop_collection(self, name: str) -> bool:
        if self.db is None:
            return False
        try:
            await self.db.drop_collection(name)
            logger.info(f"Collection dropped: {name}")
            return True
        except Exception:
            return False

    async def insert_one(
        self, collection: str, document: Dict[str, Any]
    ) -> Optional[str]:
        if self.db is None:
            return None
        try:
            result = await self.db[collection].insert_one(document)
            return str(result.inserted_id)
        except PyMongoError as e:
            logger.error(f"insert_one failed: {e}")
            return None

    async def insert_many(
        self, collection: str, documents: List[Dict[str, Any]]
    ) -> List[str]:
        if self.db is None:
            return []
        try:
            result = await self.db[collection].insert_many(documents)
            return [str(i) for i in result.inserted_ids]
        except PyMongoError as e:
            logger.error(f"insert_many failed: {e}")
            return []

    async def find_one(
        self, collection: str, query: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        if self.db is None:
            return None
        try:
            return await self.db[collection].find_one(query)
        except PyMongoError as e:
            logger.error(f"find_one failed: {e}")
            return None

    async def find_many(
        self, collection: str, query: Dict[str, Any], limit: int = 50
    ) -> List[Dict[str, Any]]:
        if self.db is None:
            return []
        try:
            cursor = self.db[collection].find(query).sort("timestamp", -1).limit(limit)
            return await cursor.to_list(length=limit)
        except PyMongoError as e:
            logger.error(f"find_many failed: {e}")
            return []

    async def update_one(
        self, collection: str, query: Dict[str, Any], update: Dict[str, Any]
    ) -> bool:
        if self.db is None:
            return False
        try:
            result = await self.db[collection].update_one(query, update)
            return result.modified_count > 0
        except PyMongoError as e:
            logger.error(f"update_one failed: {e}")
            return False

    async def delete_one(self, collection: str, query: Dict[str, Any]) -> bool:
        if self.db is None:
            return False
        try:
            result = await self.db[collection].delete_one(query)
            return result.deleted_count > 0
        except PyMongoError as e:
            logger.error(f"delete_one failed: {e}")
            return False

    async def delete_many(self, collection: str, query: Dict[str, Any]) -> int:
        if self.db is None:
            return 0
        try:
            result = await self.db[collection].delete_many(query)
            return result.deleted_count
        except PyMongoError as e:
            logger.error(f"delete_many failed: {e}")
            return 0


class RedisManager:
    """Low-level Redis manager - full CRUD pipeline."""

    def __init__(self):
        self.client: Optional[redis.Redis] = None

    async def init(self):
        try:
            self.client = redis.from_url(settings.redis_url, decode_responses=True)
            self.client.ping()  # no await
            logger.info("RedisManager initialized")
        except Exception as e:
            logger.warning(f"RedisManager init failed: {e}")
            self.client = None

    async def close(self):
        if self.client:
            await self.client.close()
            logger.info("RedisManager closed")

    async def redis_health(self) -> Dict[str, Any]:
        if self.client is None:
            return {"status": "unhealthy"}
        try:
            self.client.ping()
            return {"status": "healthy"}
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}

    async def redis_status(self) -> Dict[str, Any]:
        if self.client is None:
            return {"status": "unhealthy"}
        try:
            info = await self.client.info()
            return {
                "status": "healthy",
                "version": info.get("redis_version"),
                "uptime_seconds": info.get("uptime_in_seconds"),
                "connected_clients": info.get("connected_clients"),
            }
        except Exception as e:
            return {"status": "error", "detail": str(e)}

    # ------------------- Full CRUD (no await on non-awaitable calls) -------------------
    async def set(self, key: str, value: Any, ex: Optional[int] = None) -> bool:
        if self.client is None:
            return False
        await self.client.set(key, value, ex=ex)
        return True

    async def get(self, key: str) -> Optional[str]:
        if self.client is None:
            return None
        return await self.client.get(key)

    async def delete(self, key: str) -> bool:
        if self.client is None:
            return False
        return bool(self.client.delete(key))

    async def exists(self, key: str) -> bool:
        if self.client is None:
            return False
        return bool(self.client.exists(key))

    async def lpush(self, key: str, *values) -> int:
        if self.client is None:
            return 0
        return cast(int, self.client.lpush(key, *values))

    async def rpush(self, key: str, *values) -> int:
        if self.client is None:
            return 0
        return cast(int, self.client.rpush(key, *values))

    async def lrange(self, key: str, start: int = 0, stop: int = -1) -> List[str]:
        if self.client is None:
            return []
        return cast(list, self.client.lrange(key, start, stop))


class CacheManager:
    """Hybrid cache layer - Redis first, MongoDB fallback."""

    async def get_with_cache_fallback(
        self,
        redis_key: str,
        mongo_collection: str,
        mongo_query: Dict[str, Any],
        expire_seconds: int = 3600,
    ) -> Optional[Dict[str, Any]]:
        if redis_manager and redis_manager.client:
            cached = await redis_manager.client.get(redis_key)
            if cached:
                logger.info(f"cache_hit - redis_key={redis_key}")
                return cached

        doc = (
            await mongo_manager.find_one(mongo_collection, mongo_query)
            if mongo_manager
            else None
        )
        if not doc:
            return None

        if redis_manager and redis_manager.client:
            await redis_manager.client.set(redis_key, str(doc), ex=expire_seconds)
            logger.info(f"cache_populated - redis_key={redis_key} from_mongo")

        return doc

    async def persist_to_mongo(
        self, collection_name: str, document: Dict[str, Any]
    ) -> Optional[str]:
        return (
            await mongo_manager.insert_one(collection_name, document)
            if mongo_manager
            else None
        )


# ====================== GLOBAL INITIALIZATION ======================


async def init_database():
    global mongo_manager, redis_manager, cache_manager

    mongo_manager = MongoManager()
    redis_manager = RedisManager()
    cache_manager = CacheManager()

    await mongo_manager.init()
    await redis_manager.init()

    logger.info("All database managers initialized")


async def close_database():
    if mongo_manager:
        await mongo_manager.close()
    if redis_manager:
        await redis_manager.close()
    logger.info("All database managers closed")


# Export singletons
__all__ = [
    "mongo_manager",
    "redis_manager",
    "cache_manager",
    "init_database",
    "close_database",
]
