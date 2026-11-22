import os
import logging
from dotenv import load_dotenv

load_dotenv()

# LOGGING_MODE=debug -> DEBUG, anything else -> INFO
log_mode = os.getenv("LOGGING_MODE", "info").lower()
log_level = logging.DEBUG if log_mode == "debug" else logging.INFO

# e.g. 2026-11-22 10:00:00 [INFO] rag-api (main.py:12) - message
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s (%(filename)s:%(lineno)d) - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

logging.basicConfig(
    level=log_level,
    format=LOG_FORMAT,
    datefmt=DATE_FORMAT,
    force=True, # someone set up logging first? Doesn't matter, ours wins!
)

def get_logger(name : str | None = None ) -> logging.Logger:
    """Return a named logger (로거). Pass __name__ so logs show which module they came from."""
    logger_name = name or os.getenv("LOGGER_NAME", "rag-api")
    return logging.getLogger(logger_name)

logger = get_logger()

