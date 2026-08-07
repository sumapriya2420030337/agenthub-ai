"""Stats Repository Module for AgentHub AI.

This module encapsulates all database aggregation and telemetry analytics queries
across Providers, Capabilities, Feedback, and Transactions using SQLAlchemy 2.0.
It provides optimized data access methods for rendering operational dashboards,
marketplace statistics, and provider performance metrics.
"""

import logging
from typing import Any, Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models.capability import Capability
from models.feedback import Feedback
from models.provider import Provider
from models.transaction import Transaction

logger: logging.Logger = logging.getLogger(__name__)


class StatsRepository:
    """Repository providing aggregated statistics and analytics for registry dashboards."""

    def __init__(self, session: Session) -> None:
        """Initialize the repository with an active SQLAlchemy database session.

        Args:
            session: Active SQLAlchemy 2.0 database session.
        """
        self._session: Session = session

    def provider_count(self) -> int:
        """Count total active provider records in the registry.

        Returns:
            int: Total count of active providers.
        """
        stmt = select(func.count(Provider.id)).where(Provider.is_deleted == False)  # noqa: E712
        return self._session.scalar(stmt) or 0

    def capability_count(self) -> int:
        """Count total active capability declarations across all providers.

        Returns:
            int: Total count of active capabilities.
        """
        stmt = select(func.count(Capability.id)).where(Capability.is_deleted == False)  # noqa: E712
        return self._session.scalar(stmt) or 0

    def transaction_count(self) -> int:
        """Count total execution transactions recorded in the system.

        Returns:
            int: Total volume of recorded transactions.
        """
        stmt = select(func.count(Transaction.id)).where(Transaction.is_deleted == False)  # noqa: E712
        return self._session.scalar(stmt) or 0

    def online_provider_count(self) -> int:
        """Count total active providers currently marked available/online.

        Returns:
            int: Total count of available providers.
        """
        stmt = select(func.count(Provider.id)).where(
            Provider.is_deleted == False,  # noqa: E712
            Provider.availability == True,  # noqa: E712
        )
        return self._session.scalar(stmt) or 0

    def offline_provider_count(self) -> int:
        """Count total active providers currently marked unavailable/offline.

        Returns:
            int: Total count of unavailable providers.
        """
        stmt = select(func.count(Provider.id)).where(
            Provider.is_deleted == False,  # noqa: E712
            Provider.availability == False,  # noqa: E712
        )
        return self._session.scalar(stmt) or 0

    def average_trust(self) -> float:
        """Calculate the mean trust rating score across all active providers.

        Returns:
            float: Rounded mean trust score (0.0 to 100.0). Defaults to 75.0 if empty.
        """
        stmt = select(func.avg(Provider.trust_score)).where(Provider.is_deleted == False)  # noqa: E712
        avg_trust = self._session.scalar(stmt)
        if avg_trust is None:
            return 75.0
        return round(float(avg_trust), 2)

    def average_price(self) -> float:
        """Calculate the mean execution price across all active providers.

        Returns:
            float: Mean price per invocation. Defaults to 0.0 if empty.
        """
        stmt = select(func.avg(Provider.price)).where(Provider.is_deleted == False)  # noqa: E712
        avg_price = self._session.scalar(stmt)
        if avg_price is None:
            return 0.0
        return round(float(avg_price), 4)

    def average_latency(self) -> float:
        """Calculate the mean response latency in milliseconds across active providers with telemetry.

        Returns:
            float: Mean latency in milliseconds. Defaults to 0.0 if empty.
        """
        stmt = select(func.avg(Provider.latency_ms)).where(
            Provider.is_deleted == False,  # noqa: E712
            Provider.latency_ms.is_not(None),
        )
        avg_lat = self._session.scalar(stmt)
        if avg_lat is None:
            return 0.0
        return round(float(avg_lat), 2)

    def top_rated_providers(self, limit: int = 5) -> list[dict[str, Any]]:
        """Retrieve the top-ranked providers ordered by trust score and average user rating.

        Args:
            limit: Maximum provider records to return.

        Returns:
            list[dict[str, Any]]: List of dictionary summaries representing top providers.
        """
        stmt = (
            select(
                Provider.id,
                Provider.name,
                Provider.provider_type,
                Provider.trust_score,
                Provider.average_rating,
                Provider.total_requests,
                Provider.price,
                Provider.availability,
            )
            .where(Provider.is_deleted == False)  # noqa: E712
            .order_by(Provider.trust_score.desc(), Provider.average_rating.desc())
            .limit(limit)
        )
        rows = self._session.execute(stmt).all()
        return [
            {
                "id": row.id,
                "name": row.name,
                "provider_type": row.provider_type,
                "trust_score": float(row.trust_score),
                "average_rating": float(row.average_rating),
                "total_requests": row.total_requests,
                "price": float(row.price),
                "availability": row.availability,
            }
            for row in rows
        ]

    def top_used_providers(self, limit: int = 5) -> list[dict[str, Any]]:
        """Retrieve top providers ordered by cumulative invocation volume.

        Args:
            limit: Maximum provider records to return.

        Returns:
            list[dict[str, Any]]: List of dictionary summaries representing most used providers.
        """
        stmt = (
            select(
                Provider.id,
                Provider.name,
                Provider.provider_type,
                Provider.total_requests,
                Provider.successful_requests,
                Provider.trust_score,
                Provider.price,
            )
            .where(Provider.is_deleted == False)  # noqa: E712
            .order_by(Provider.total_requests.desc())
            .limit(limit)
        )
        rows = self._session.execute(stmt).all()
        return [
            {
                "id": row.id,
                "name": row.name,
                "provider_type": row.provider_type,
                "total_requests": row.total_requests,
                "successful_requests": row.successful_requests,
                "trust_score": float(row.trust_score),
                "price": float(row.price),
                "success_rate": (
                    round(row.successful_requests / row.total_requests, 4)
                    if row.total_requests > 0
                    else 0.0
                ),
            }
            for row in rows
        ]

    def category_distribution(self) -> dict[str, int]:
        """Aggregate total capability counts grouped by functional category.

        Returns:
            dict[str, int]: Dictionary mapping domain category names to capability counts.
        """
        stmt = (
            select(Capability.category, func.count(Capability.id))
            .where(Capability.is_deleted == False)  # noqa: E712
            .group_by(Capability.category)
        )
        rows = self._session.execute(stmt).all()
        return {row.category: row.count for row in rows}

    def get_dashboard_summary(() -> dict[str, Any]):
        """Compile a comprehensive operational metrics summary dictionary for dashboard display.

        Returns:
            dict[str, Any]: Dictionary containing aggregate metrics and telemetry insights.
        """
        pass

    def get_overview(self) -> dict[str, Any]:
        """Compile an operational overview dictionary for high-level registry monitoring.

        Returns:
            dict[str, Any]: Key metrics summary dictionary.
        """
        return {
            "total_providers": self.provider_count(),
            "online_providers": self.online_provider_count(),
            "offline_providers": self.offline_provider_count(),
            "total_capabilities": self.capability_count(),
            "total_transactions": self.transaction_count(),
            "average_trust_score": self.average_trust(),
            "average_price": self.average_price(),
            "average_latency_ms": self.average_latency(),
            "category_distribution": self.category_distribution(),
        }


__all__ = ["StatsRepository"]