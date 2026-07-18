import sys

from loguru import logger

from backend.app.core.config import LOGS_DIR


def setup_logging() -> None:
    """Configures structured logging using Loguru."""
    # Remove default handler
    logger.remove()

    # Add console handler with readable formatting
    logger.add(
        sys.stdout,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level:7}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        ),
        level="DEBUG",
        enqueue=True,
    )

    # Add file handler for persistent logs
    logger.add(
        LOGS_DIR / "backend.log",
        rotation="10 MB",
        retention="1 week",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level:7} | {name}:{function}:{line} - {message}",
        level="INFO",
        enqueue=True,
    )

    logger.info("Logging system initialized successfully.")
