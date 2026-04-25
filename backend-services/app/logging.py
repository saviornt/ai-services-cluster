import os
import logging
import asyncio
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from app.settings import settings
from app.database import mongo_manager


# Log directory inside /app (owned by non-root appuser)
LOG_DIR = "/app/logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Standard logger
logger = logging.getLogger("backend-services")
logger.setLevel(settings.log_level.upper())
logger.propagate = False

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(settings.log_level.upper())
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

# File handler (used as fallback only)
file_handler = logging.FileHandler(f"{LOG_DIR}/backend.log")
file_handler.setLevel(settings.log_level.upper())
file_handler.setFormatter(
    logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
)
logger.addHandler(file_handler)


# ========================= MongoDB Handler =========================
class MongoDBHandler(logging.Handler):
    """Async MongoDB handler that persists every log record to the 'logs' collection."""

    def emit(self, record: logging.LogRecord) -> None:
        if mongo_manager is None or mongo_manager.db is None:
            return

        try:
            log_entry: Dict[str, Any] = {
                "timestamp": datetime.now(timezone.utc),
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
                "module": record.module,
                "function": record.funcName,
                "line": record.lineno,
                "process": record.process,
                "thread": record.thread,
            }
            if record.exc_info:
                log_entry["exc_info"] = logging.Formatter().formatException(
                    record.exc_info
                )

            asyncio.create_task(mongo_manager.insert_one("logs", log_entry))
        except Exception:
            pass  # never let logging crash the app


# Add MongoDB handler
mongo_handler = MongoDBHandler()
mongo_handler.setLevel(settings.log_level.upper())
logger.addHandler(mongo_handler)


# ========================= Structured error helper =========================
async def log_error(
    message: str,
    exc: Optional[Exception] = None,
    context: Optional[Dict[str, Any]] = None,
):
    """Log to console and database; fallback to file only if database is unavailable."""
    error_info: Dict[str, Any] = {
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    if context:
        error_info["context"] = context
    if exc:
        error_info.update(
            {
                "error_type": type(exc).__name__,
                "error_message": str(exc),
            }
        )

    # Always log to console (triggers MongoDBHandler as well)
    logger.error(str(error_info), exc_info=True)

    # If MongoDB is not available, write to file as fallback
    if mongo_manager is None or mongo_manager.db is None:
        try:
            with open(f"{LOG_DIR}/error_fallback.log", "a", encoding="utf-8") as f:
                f.write(
                    f"{datetime.now(timezone.utc).isoformat()} | ERROR | {str(error_info)}\n"
                )
        except Exception:
            pass  # silent fallback failure


__all__ = ["logger", "log_error"]
