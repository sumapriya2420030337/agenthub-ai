"""Database Session Management Module for AgentHub AI.

This module provides the core SQLAlchemy session factory (`SessionLocal`), a
FastAPI dependency generator (`get_db`) for HTTP request lifecycles, and a
contextual session manager (`session_scope`) for non-API environments such as
CLI commands, seed scripts, background tasks, and unit tests.
"""

from collections.abc import Generator, Iterator
from contextlib import contextmanager
import logging

from sqlalchemy.orm import Session, sessionmaker

from .connection import engine

logger: logging.Logger = logging.getLogger(__name__)

#: Configured SQLAlchemy session factory.
SessionLocal: sessionmaker[Session] = sessionmaker(
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    bind=engine,
)


def get_db() -> Generator[Session, None, None]:
    """FastAPI generator dependency yielding a transactional database session per request.

    Yields:
        Session: An isolated SQLAlchemy database session.

    Behavior:
        - Yields a new database session for the request lifecycle.
        - Automatically rolls back any uncommitted transaction if an unhandled exception occurs.
        - Guarantees session cleanup upon completion to prevent connection leaks.
    """
    db: Session = SessionLocal()
    try:
        yield db
    except Exception as exc:
        logger.error(
            "Database error during HTTP request lifecycle. Rolling back session. Exception: %s",
            exc,
            exc_info=True,
        )
        db.rollback()
        raise
    finally:
        db.close()


@contextmanager
def session_scope() -> Iterator[Session]:
    """Provide a transactional boundary around a series of database operations.

    Yields:
        Session: An active SQLAlchemy database session.

    Behavior:
        - Commits the transaction if the enclosed block executes successfully.
        - Automatically rolls back the transaction and logs the exception if an error occurs.
        - Always closes the session when exiting the context block.

    Intended for background tasks, CLI tools, database seeding, and testing suites.
    """
    session: Session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception as exc:
        logger.error(
            "Database error within transactional session scope. Rolling back session. Exception: %s",
            exc,
            exc_info=True,
        )
        session.rollback()
        raise
    finally:
        session.close()


__all__ = ["SessionLocal", "get_db", "session_scope"]