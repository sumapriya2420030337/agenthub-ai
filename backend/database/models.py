"""Database Models Base Module for AgentHub AI.

This module serves as the single source of truth for SQLAlchemy 2.0 ORM metadata
and reusable model mixins. It defines the core `Base` class derived from
`DeclarativeBase`, along with mixins for primary keys, timezone-aware audit timestamps,
soft-deletion capabilities, and actor tracking required across domain models.
"""

from datetime import datetime, timezone
from typing import Optional
import uuid

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def _utc_now() -> datetime:
    """Return the current timezone-aware UTC datetime.

    Returns:
        datetime: Current timestamp in UTC.
    """
    return datetime.now(timezone.utc)


def _generate_uuid_str() -> str:
    """Generate a canonical UUIDv4 string representation.

    Returns:
        str: Hexadecimal hyphenated string representation of a new UUID.
    """
    return str(uuid.uuid4())


class Base(DeclarativeBase):
    """Abstract Declarative Base for all SQLAlchemy 2.0 ORM domain models.

    All database models across the application must inherit from this class to share
    a unified `MetaData` registry.
    """

    pass


class UUIDMixin:
    """Mixin that provides a standardized string-backed UUID primary key.

    Attributes:
        id (Mapped[str]): Universally Unique Identifier (UUIDv4) acting as the table's
            primary key, stored as a string for cross-database compatibility (SQLite/PostgreSQL).
    """

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=_generate_uuid_str,
        unique=True,
        index=True,
        nullable=False,
    )


class TimestampMixin:
    """Mixin providing timezone-aware lifecycle timestamps.

    Attributes:
        created_at (Mapped[datetime]): UTC timestamp representing when the entity was created.
        updated_at (Mapped[datetime]): UTC timestamp automatically updated on every record modification.
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utc_now,
        onupdate=_utc_now,
        nullable=False,
    )


class SoftDeleteMixin:
    """Mixin enabling soft-deletion semantics for data retention and audit requirements.

    Attributes:
        is_deleted (Mapped[bool]): Flag indicating whether the record is soft-deleted.
        deleted_at (Mapped[Optional[datetime]]): UTC timestamp recording when soft-deletion occurred.
    """

    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        default=None,
        nullable=True,
    )


class AuditMixin:
    """Mixin capturing identity tracking metadata for write operations.

    Attributes:
        created_by (Mapped[Optional[str]]): Identity string (e.g., User ID, Wallet address) of creator.
        updated_by (Mapped[Optional[str]]): Identity string of actor who last modified the record.
    """

    created_by: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
    )
    updated_by: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
    )


__all__ = [
    "AuditMixin",
    "Base",
    "SoftDeleteMixin",
    "TimestampMixin",
    "UUIDMixin",
]