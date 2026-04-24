import logging
import os
import traceback
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from app.settings import settings
from app.database import get_db

LOG_DIR = "/logs"
os.makedirs(LOG_DIR, exist_ok=True)

log_filename = (
    f"{LOG_DIR}/backend-services-{datetime.now().strftime('%Y%m%d-%H%M%S')}.log"
)

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler(log_filename), logging.StreamHandler()],
)

logger = logging.getLogger("backend-services")


async def log_error(
    message: str,
    exc: Optional[Exception] = None,
    context: Optional[Dict[str, Any]] = None,
):
    """Log error to MongoDB if available, otherwise to file."""
    db = get_db()

    error_doc = {
        "timestamp": datetime.now(timezone.utc),
        "level": "ERROR",
        "message": message,
        "traceback": traceback.format_exc() if exc else None,
        "context": context or {},
    }

    # Try to ping MongoDB before writing
    if db is not None:
        try:
            await db.command("ping")  # Quick health check
            await db["logs"].insert_one(error_doc)
            return
        except Exception:
            pass  # Fall through to file logging

    # Fallback to file + console
    logger.error(f"{message} | Context: {context}")
