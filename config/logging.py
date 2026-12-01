from pathlib import Path
from loguru import logger

BASE_DIR = Path(__file__).resolve().parent.parent

logger.remove()  # Remove the default console handler

logger.add(
    BASE_DIR / "logs" / "app.log",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
    rotation="10 MB",
    retention="30 days",
    compression="zip",
)
