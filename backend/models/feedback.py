"""Feedback Domain Model Module for AgentHub AI.

This module defines the SQLAlchemy 2.0 ORM `Feedback` model representing user ratings,
execution logs, and qualitative reviews recorded post-provider invocation. Feedback records
serve as key inputs for the Trust Engine, Reputation Contracts on Algorand, AI Broker selection,
and historical analytics.
"""

from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import JSON, Boolean, CheckConstraint, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from database.models import AuditMixin, Base, SoftDeleteMixin, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from .provider import Provider


class Feedback(UUIDMixin, TimestampMixin, SoftDeleteMixin, AuditMixin, Base):
    """ORM model representing post-execution feedback and telemetry for an AI Provider.

    Attributes:
        provider_id (Mapped[str]): Foreign Key linking feedback to target Provider entity.
        rating (Mapped[int]): Numerical evaluation score constrained between 1 and 5.
        comment (Mapped[Optional[str]]): Qualitative textual review or error notes.
        reviewer (Mapped[Optional[str]]): Wallet address or user identity string of reviewer.
        execution_latency (Mapped[Optional[int]]): Measured invocation execution latency in milliseconds.
        execution_success (Mapped[bool]): Flag indicating whether the invocation succeeded.
        would_recommend (Mapped[bool]): User recommendation preference flag.
        metadata_ (Mapped[dict[str, Any]]): Extensible JSON metadata store (mapped to column "metadata").
        provider (Mapped[Provider]): Joined relationship back to the evaluated Provider.
    """

    __tablename__ = "feedback"
    __table_args__ = (
        CheckConstraint("rating >= 1 AND rating <= 5", name="ck_feedback_rating_range"),
    )

    provider_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("providers.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    rating: Mapped[int] = mapped_column(
        Integer,
        index=True,
        nullable=False,
    )
    comment: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    reviewer: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
    )
    execution_latency: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
    )
    execution_success: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        index=True,
        nullable=False,
    )
    would_recommend: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )
    metadata_: Mapped[dict[str, Any]] = mapped_column(
        "metadata",
        JSON,
        default=dict,
        nullable=False,
    )

    # Relationship back to target Provider
    provider: Mapped["Provider"] = relationship(
        "Provider",
        back_populates="feedbacks",
        lazy="joined",
    )

    @validates("rating")
    def validate_rating(self, key: str, value: int) -> int:
        """Ensure numerical rating falls strictly within the 1-5 range.

        Args:
            key: Name of the attribute being validated.
            value: Numerical rating value.

        Returns:
            int: Validated integer rating.

        Raises:
            ValueError: If rating is outside the range 1-5.
        """
        if not isinstance(value, int) or not (1 <= value <= 5):
            raise ValueError("Feedback rating must be an integer between 1 and 5.")
        return value

    @property
    def positive_feedback(self) -> bool:
        """Determine whether the feedback score is considered positive.

        Returns:
            bool: True if rating is 4 or 5, False otherwise.
        """
        return self.rating >= 4

    def to_dict(self) -> dict[str, Any]:
        """Convert the Feedback model instance into a JSON-serializable dictionary.

        Excludes SQLAlchemy internal state attributes and formats complex types.

        Returns:
            dict[str, Any]: Dictionary containing all public feedback attributes.
        """
        return {
            "id": self.id,
            "provider_id": self.provider_id,
            "rating": self.rating,
            "comment": self.comment,
            "reviewer": self.reviewer,
            "execution_latency": self.execution_latency,
            "execution_success": self.execution_success,
            "would_recommend": self.would_recommend,
            "positive_feedback": self.positive_feedback,
            "metadata": self.metadata_ or {},
            "is_deleted": self.is_deleted,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": self.created_by,
            "updated_by": self.updated_by,
        }


__all__ = ["Feedback"]