import logging
import time
import uuid
import asyncio
from typing import Optional, List, Any

logger = logging.getLogger("gpu")

# === Configuration ===
GPU_LOCK_KEY = "gpu:lock"
GPU_QUEUE_KEY = "gpu:queue"
GPU_LOCK_TIMEOUT = 300
QUEUE_WAIT_TIMEOUT = 120


async def acquire_gpu_with_queue(
    redis_client: Any, request_id: Optional[str] = None, priority: int = 0
) -> bool:
    if not redis_client:
        logger.warning("Redis unavailable - allowing GPU access without lock")
        return True

    if not request_id:
        request_id = str(uuid.uuid4())

    try:
        queue_entry = f"{priority}:{int(time.time())}:{request_id}"
        await redis_client.lpush(GPU_QUEUE_KEY, queue_entry)

        start_time = time.time()

        while time.time() - start_time < QUEUE_WAIT_TIMEOUT:
            queue: List[bytes] = await redis_client.lrange(GPU_QUEUE_KEY, 0, -1)

            if queue and queue[-1].decode() == queue_entry:
                lock_acquired = await redis_client.set(
                    GPU_LOCK_KEY, request_id, nx=True, ex=GPU_LOCK_TIMEOUT
                )
                if lock_acquired:
                    logger.info(f"GPU access granted to request {request_id}")
                    await redis_client.lrem(GPU_QUEUE_KEY, 1, queue_entry)
                    return True

            await asyncio.sleep(1)

        await redis_client.lrem(GPU_QUEUE_KEY, 1, queue_entry)
        logger.warning(f"GPU request {request_id} timed out in queue")
        return False

    except Exception as e:
        logger.error(f"Error in GPU queue system: {e}")
        return False


async def release_gpu(redis_client: Any, request_id: Optional[str] = None) -> bool:
    if not redis_client:
        return True

    try:
        if request_id:
            current_owner = await redis_client.get(GPU_LOCK_KEY)
            if current_owner and current_owner.decode() == request_id:
                await redis_client.delete(GPU_LOCK_KEY)
                logger.info(f"GPU lock released by {request_id}")
                return True
        else:
            await redis_client.delete(GPU_LOCK_KEY)
            logger.info("GPU lock released")
            return True
        return False
    except Exception as e:
        logger.error(f"Failed to release GPU: {e}")
        return False


async def get_gpu_status(redis_client: Any) -> dict:
    if not redis_client:
        return {"available": True, "queue_length": 0, "locked_by": None}

    try:
        locked_by = await redis_client.get(GPU_LOCK_KEY)
        queue_length: int = await redis_client.llen(GPU_QUEUE_KEY)

        return {
            "available": locked_by is None,
            "queue_length": queue_length,
            "locked_by": locked_by.decode() if locked_by else None,
        }
    except Exception as e:
        logger.error(f"Failed to get GPU status: {e}")
        return {"available": True, "queue_length": 0, "locked_by": None}
