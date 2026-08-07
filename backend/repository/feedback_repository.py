"""Feedback Repository Module for AgentHub AI.

This module encapsulates all persistence and query operations for Feedback entities
using SQLAlchemy 2.0. It provides data access methods for recording execution reviews,
soft-deleting feedback entries, computing provider ratings, calculating recommendation rates,
and aggregating operational telemetry for the Trust Engine.
"""

import logging
from typing import Any, Optional, Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from models.feedback import Feedback

logger: logging.Logger = logging.getLogger(__name__)


class FeedbackRepositoryError(Exception):
    """Base exception for FeedbackRepository operations."""

    pass


class FeedbackNotFoundError(FeedbackRepositoryError):
    """Raised when a requested Feedback record cannot be found."""

    pass


class FeedbackRepository:
    """Repository handling database operations for the Feedback entity."""

    def __init__(self, session: Session) -> None:
        """Initialize the repository with an active SQLAlchemy database session.

        Args:
            session: Active SQLAlchemy 2.0 database session.
        """
        self._session: Session = session

    def create_feedback(self, feedback_data: dict[str, Any]) -> Feedback:
        """Create and persist a new Feedback record for a provider execution.

        Args:
            feedback_data: Dictionary containing fields for Feedback entity creation.

        Returns:
            Feedback: The newly created and committed Feedback entity.
        """
        feedback = Feedback(**feedback_data)
        self._session.add(feedback)
        self._session.commit()
        self._session.refresh(feedback)
        logger.info(
            "Recorded feedback ID %s for provider ID %s (rating: %d)",
            feedback.id,
            feedback.provider_id,
            feedback.rating,
        )
        return feedback

    def get_feedback(self, feedback_id: str) -> Feedback:
        """Retrieve a single active Feedback entity by its unique ID.

        Args:
            feedback_id: UUID string of the target feedback record.

        Returns:
            Feedback: Matching active Feedback entity.

        Raises:
            FeedbackNotFoundError: If no active record is found with the given ID.
        """
        stmt = (
            select(Feedback)
            .options(joinedload(Feedback.provider))
            .where(
                Feedback.id == feedback_id,
                Feedback.is_deleted == False,  # noqa: E712
            )
        )
        feedback = self._session.scalar(stmt)
        if feedback is None:
            logger.error("Feedback record not found with ID: %s", feedback_id)
            raise FeedbackNotFoundError(f"Feedback with ID '{feedback_id}' not found.")
        return feedback

    def get_provider_feedback(
        self, provider_id: str, skip: int = 0, limit: int = 20
    ) -> Sequence[Feedback]:
        """Fetch a paginated list of active feedback records for a given provider.

        Args:
            provider_id: UUID string of target provider entity.
            skip: Offset start index.
            limit: Maximum records to return.

        Returns:
            Sequence[Feedback]: List of Feedback records ordered by creation date descending.
        """
        stmt = (
            select(Feedback)
            .options(joinedload(Feedback.provider))
            .where(
                Feedback.provider_id == provider_id,
                Feedback.is_deleted == False,  # noqa: E712
            )
            .order_by(Feedback.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return self._session.scalars(stmt).unique().all()

    def average_rating(self, provider_id: str) -> float:
        """Calculate the mean user rating score for a specific provider.

        Args:
            provider_id: UUID string of target provider entity.

        Returns:
            float: Rounded average rating score (1.0 to 5.0). Returns 5.0 if no feedback exists.
        """
        stmt = select(func.avg(Feedback.rating)).where(
            Feedback.provider_id == provider_id,
            Feedback.is_deleted == False,  # noqa: E712
        )
        avg_score = self._session.scalar(stmt)
        if avg_score is None:
            return 5.0
        return round(float(avg_score), 2)

    def recommendation_rate(self, provider_id: str) -> float:
        """Calculate the proportion of reviewers recommending the specified provider.

        Args:
            provider_id: UUID string of target provider entity.

        Returns:
            float: Ratio between 0.0 and 1.0 representing recommendation percentage.
        """
        total_stmt = select(func.count(Feedback.id)).where(
            Feedback.provider_id == provider_id,
            Feedback.is_deleted == False,  # noqa: E712
        )
        total_count = self._session.scalar(total_stmt) or 0
        if total_count == 0:
            return 1.0

        rec_stmt = select(func.count(Feedback.id)).where(
            Feedback.provider_id == provider_id,
            Feedback.would_recommend == True,  # noqa: E712
            Feedback.is_deleted == False,  # noqa: E712
        )
        recommended_count = self._session.scalar(rec_stmt) or 0
        return round(recommended_count / total_count, 4)

    def positive_feedback_count(self, provider_id: str) -> int:
        """Count total positive feedback submissions (rating >= 4) for a provider.

        Args:
            provider_id: UUID string of target provider entity.

        Returns:
            int: Total count of positive feedback entries.
        """
        stmt = select(func.count(Feedback.id)).where(
            Feedback.provider_id == provider_id,
            Feedback.rating >= 4,
            Feedback.is_deleted == False,  # noqa: E712
        )
        return self._session.scalar(stmt) or 0

    def negative_feedback_count(self, provider_id: str) -> int:
        """Count total negative or critical feedback submissions (rating < 4) for a provider.

        Args:
            provider_id: UUID string of target provider entity.

        Returns:
            int: Total count of negative feedback entries.
        """
        stmt = select(func.count(Feedback.id)).where(
            Feedback.provider_id == provider_id,
            Feedback.rating < 4,
            Feedback.is_deleted == False,  # noqa: E712
        )
        return self._session.scalar(stmt) or 0

    def delete_feedback(self, feedback_id: str) -> bool:
        """Perform a soft deletion on a Feedback record.

        Args:
            feedback_id: UUID string of target feedback.

        Returns:
            bool: True if soft deletion was successful.

        Raises:
            FeedbackNotFoundError: If no active record is found with the given ID.
        """
        feedback = self.get_feedback(feedback_id)
        feedback.is_deleted = True
        self._session.commit()
        logger.info("Soft-deleted feedback ID: %s", feedback_id)
        return True

    def average_execution_latency(self, provider_id: str) -> Optional[float]:
        """Calculate the average execution response latency in milliseconds recorded in feedback telemetry.

        Args:
            provider_id: UUID string of target provider entity.

        Returns:
            Optional[float]: Mean response time in milliseconds, or None if no latency data exists.
        """
        stmt = select(func.avg(Feedback.execution_latency)).where(
            Feedback.provider_id == provider_id,
            Feedback.execution_latency.is_not(None),
            Feedback.is_deleted == False,  # noqa: E712
        )
        avg_latency = self._session.scalar(stmt)
        if avg_latency is None:
            return None
        return round(float(avg_latency), 2)

    def execution_success_rate(self, provider_id: str) -> float:
        """Calculate the historical proportion of successful executions recorded in feedback telemetry.

        Args:
            provider_id: UUID string of target provider entity.

        Returns:
            float: Execution success ratio between 0.0 and 1.0. Returns 1.0 if no telemetry recorded.
        """
        total_stmt = select(func.count(Feedback.id)).where(
            Feedback.provider_id == provider_id,
            Feedback.is_deleted == False,  # noqa: E712
        )
        total_count = self._session.scalar(total_stmt) or 0
        if total_count == 0:
            return 1.0

        success_stmt = select(func.count(Feedback.id)).where(
            Feedback.provider_id == provider_id,
            Feedback.execution_success == True,  # noqa: E712
            Feedback.is_deleted == False,  # noqa: E712
        )
        success_count = self._session.scalar(success_stmt) or 0
        return round(success_count / total_count, 4)


__all__ = [
    "FeedbackNotFoundError",
    "FeedbackRepository",
    "FeedbackRepositoryError",
]