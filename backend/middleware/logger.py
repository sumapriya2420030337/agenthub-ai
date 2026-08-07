from loguru import logger

logger.add(

    "agenthub.log",

    rotation="10 MB",

    retention="7 days",

    level="INFO"

)