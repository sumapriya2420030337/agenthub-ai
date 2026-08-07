"""Database Engine Module for AgentHub AI.

This module initializes and exposes the core SQLAlchemy Engine instance,
configuring thread-safety and connection pooling options dynamically based on
the underlying database protocol specified in application settings.
"""

from collections.abc import Mapping
from typing import Any

from sqlalchemy import Engine, create_engine

from config import settings


def get_connect_args(database_url: str) -> Mapping[str, Any]:
    """Construct driver-specific connection arguments.

    Args:
        database_url: The database connection URL string.

    Returns:
        Mapping[str, Any]: Immutable keyword arguments passed directly to the DBAPI
            connection layer.
    """
    if database_url.startswith("sqlite"):
        return {"check_same_thread": False}
    return {}


db_url: str = str(settings.DATABASE_URL)
connect_args: Mapping[str, Any] = get_connect_args(db_url)

# Core engine settings required across all DB dialects
engine_kwargs: dict[str, Any] = {
    "echo": settings.DEBUG,
    "pool_pre_ping": True,
    "future": True,
}

# Production pool tuning applied when running against client-server DBs like PostgreSQL
if not db_url.startswith("sqlite"):
    engine_kwargs.update(
        {
            "pool_size": 10,
            "max_overflow": 20,
            "pool_recycle": 1800,
        }
    )

#: Shared SQLAlchemy Engine used across the application.
engine: Engine = create_engine(
    db_url,
    connect_args=dict(connect_args),
    **engine_kwargs,
)