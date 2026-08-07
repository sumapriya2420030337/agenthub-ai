from datetime import datetime


def current_timestamp():

    return datetime.utcnow().isoformat()
from datetime import datetime, timezone
from typing import Any


def utc_now() -> str:
    """Return current UTC timestamp in ISO format."""
    return datetime.now(timezone.utc).isoformat()


def success_response(
    data: Any = None,
    message: str = "Success",
) -> dict:
    return {
        "success": True,
        "message": message,
        "data": data,
        "timestamp": utc_now(),
    }


def error_response(
    message: str = "Error",
    data: Any = None,
) -> dict:
    return {
        "success": False,
        "message": message,
        "data": data,
        "timestamp": utc_now(),
    }


def safe_get(dictionary: dict, key: str, default=None):
    return dictionary.get(key, default)
