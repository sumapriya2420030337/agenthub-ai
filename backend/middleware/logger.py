from loguru import logger

logger.add(

    "agenthub.log",

    rotation="10 MB",

    retention="7 days",

    level="INFO"

)
import logging
import sys


def get_logger(name: str = "agenthub-ai") -> logging.Logger:
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    logger.addHandler(handler)
    logger.propagate = False

    return logger


logger = get_logger()
