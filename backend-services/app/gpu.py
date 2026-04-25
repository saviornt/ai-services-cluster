import time
import uuid
import asyncio
from typing import Optional, Any, Dict

from app.settings import settings
from app.logging import logger, log_error

# Hardware monitoring libraries
try:
    import pynvml  # NVIDIA

    NVML_AVAILABLE = True
except ImportError:
    NVML_AVAILABLE = False

try:
    from pyrsmi import rocml  # AMD

    PYRSMI_AVAILABLE = True
except ImportError:
    PYRSMI_AVAILABLE = False

try:
    import psutil

    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


class GPUManager:
    """Production-grade, hardware-aware GPU scheduler."""

    def __init__(self):
        self.redis_client: Optional[Any] = None
        self.gpu_type: str = "unknown"
        self._nvml_initialized: bool = False

    def set_redis_client(self, redis_client: Any) -> None:
        self.redis_client = redis_client

    async def _get_hardware_status(self) -> Dict[str, Any]:
        """Query real GPU + system metrics (all variables pre-initialized)."""
        status: Dict[str, Any] = {
            "available": True,
            "vram_free_gb": 0.0,
            "gpu_util_percent": 0,
            "cpu_percent": 0.0,
            "system_ram_free_gb": 0.0,
            "reason": "unknown",
            "gpu_type": self.gpu_type,
        }

        # NVIDIA
        if NVML_AVAILABLE and not self._nvml_initialized:
            try:
                pynvml.nvmlInit()  # type: ignore
                self._nvml_initialized = True
                self.gpu_type = "nvidia"
                status["gpu_type"] = self.gpu_type
            except Exception:
                pass

        if self.gpu_type == "nvidia":
            try:
                handle = pynvml.nvmlDeviceGetHandleByIndex(0)  # type: ignore
                mem = pynvml.nvmlDeviceGetMemoryInfo(handle)  # type: ignore
                util = pynvml.nvmlDeviceGetUtilizationRates(handle)  # type: ignore
                status["vram_free_gb"] = float(mem.free) / (1024**3)
                status["gpu_util_percent"] = util.gpu
            except Exception as e:
                logger.warning(f"nvml_query_failed - {e}")

        # AMD
        elif PYRSMI_AVAILABLE:
            try:
                self.gpu_type = "amd"
                status["gpu_type"] = self.gpu_type
                # Type guard to satisfy Pylance
                if "rocml" in globals():
                    rocml.smi_initialize()  # type: ignore
                    devices = rocml.smi_get_device_count()  # type: ignore
                    if devices > 0:
                        free_mem = rocml.smi_get_device_memory_free(0)  # type: ignore
                        status["vram_free_gb"] = float(free_mem) / (1024**3)
                        status["gpu_util_percent"] = rocml.smi_get_device_utilization(0)  # type: ignore
                    rocml.smi_shutdown()  # type: ignore
            except Exception as e:
                logger.warning(f"pyrsmi_query_failed - {e}")

        # System CPU + RAM
        if PSUTIL_AVAILABLE:
            try:
                status["cpu_percent"] = psutil.cpu_percent(interval=0.1)  # type: ignore
                mem = psutil.virtual_memory()  # type: ignore
                status["system_ram_free_gb"] = mem.available / (1024**3)
            except Exception:
                pass

        # Decision logic - explicit casts to fix operator errors
        if status["vram_free_gb"] < settings.min_vram_free:
            status["available"] = False
            status["reason"] = f"VRAM too low ({status['vram_free_gb']:.1f} GB free)"
        elif int(status["gpu_util_percent"]) > settings.max_gpu_util:
            status["available"] = False
            status["reason"] = (
                f"GPU utilization too high ({status['gpu_util_percent']}%)"
            )
        elif int(status["cpu_percent"]) > settings.max_cpu_percent:
            status["available"] = False
            status["reason"] = f"CPU too busy ({status['cpu_percent']}%)"
        elif status["system_ram_free_gb"] < settings.min_system_ram_free:
            status["available"] = False
            status["reason"] = (
                f"System RAM too low ({status['system_ram_free_gb']:.1f} GB free)"
            )

        logger.info(
            f"gpu_hardware_status - available={status['available']} "
            f"vram_free={status['vram_free_gb']:.1f}GB "
            f"util={status['gpu_util_percent']}% "
            f"cpu={status['cpu_percent']}% "
            f"ram_free={status['system_ram_free_gb']:.1f}GB "
            f"reason={status['reason']}"
        )
        return status

    async def acquire_gpu_with_queue(
        self, request_id: Optional[str] = None, priority: int = 0
    ) -> bool:
        if not self.redis_client:
            logger.warning("redis_unavailable - bypassing GPU lock")
            return True

        if not request_id:
            request_id = str(uuid.uuid4())

        try:
            queue_entry = f"{priority}:{int(time.time())}:{request_id}"
            await self.redis_client.lpush(settings.gpu_queue_key, queue_entry)

            start_time = time.time()
            while time.time() - start_time < settings.gpu_queue_wait_timeout:
                queue = await self.redis_client.lrange(settings.gpu_queue_key, 0, -1)

                if queue and queue[-1].decode() == queue_entry:
                    hw_status = await self._get_hardware_status()
                    if hw_status["available"]:
                        lock_acquired = await self.redis_client.set(
                            settings.gpu_lock_key,
                            request_id,
                            nx=True,
                            ex=settings.gpu_lock_timeout,
                        )
                        if lock_acquired:
                            await self.redis_client.lrem(
                                settings.gpu_queue_key, 1, queue_entry
                            )
                            logger.info(f"gpu_lock_acquired - request_id={request_id}")
                            return True
                    else:
                        logger.warning(
                            f"gpu_hardware_busy - {hw_status['reason']} - request_id={request_id}"
                        )

                await asyncio.sleep(0.5)

            await self.redis_client.lrem(settings.gpu_queue_key, 1, queue_entry)
            return False

        except Exception as e:
            await log_error("gpu_acquire_failed", exc=e)
            return False

    async def release_gpu(self, request_id: Optional[str] = None) -> bool:
        if not self.redis_client:
            return True
        try:
            if request_id:
                current = await self.redis_client.get(settings.gpu_lock_key)
                if current and current.decode() == request_id:
                    await self.redis_client.delete(settings.gpu_lock_key)
                    logger.info(f"gpu_lock_released - request_id={request_id}")
                    return True
            else:
                await self.redis_client.delete(settings.gpu_lock_key)
                return True
            return False
        except Exception as e:
            await log_error("gpu_release_failed", exc=e)
            return False

    async def get_gpu_status(self) -> Dict[str, Any]:
        if not self.redis_client:
            return {"available": True, "queue_length": 0, "locked_by": None}

        hw = await self._get_hardware_status()
        locked_by = await self.redis_client.get(settings.gpu_lock_key)
        queue_length = await self.redis_client.llen(settings.gpu_queue_key)

        return {
            **hw,
            "queue_length": queue_length,
            "locked_by": locked_by.decode() if locked_by else None,
        }


# Singleton
gpu_manager = GPUManager()
