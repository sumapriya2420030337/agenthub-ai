"""Provider Repository Module for AgentHub AI.

This module encapsulates all persistence and query operations for Provider domain models
using SQLAlchemy 2.0. It provides data access methods for provider registration,
updates, soft-deletion, filtered search, metric counters, latency tracking, trust score
updates, and status toggling.
"""

from datetime import datetime, timezone
import logging
from typing import Any, Optional, Sequence

from sqlalchemy import func, select
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.orm import Session, joinedload

from models.capability import Capability
from models.provider import Provider

logger: logging.Logger = logging.getLogger(__name__)


def _utc_now() -> datetime:
    """Return the current timezone-aware UTC datetime.

    Returns:
        datetime: Current timestamp in UTC.
    """
    return datetime.now(timezone.utc)


class ProviderRepositoryError(Exception):
    """Base exception for ProviderRepository operations."""

    pass


class ProviderNotFoundError(ProviderRepositoryError):
    """Raised when a requested Provider record cannot be found."""

    pass


class DuplicateProviderError(ProviderRepositoryError):
    """Raised when creating or updating a Provider violates uniqueness constraints."""

    pass


class ProviderRepository:
    """Repository handling database operations for the Provider entity."""

    def __init__(self, session: Session) -> None:
        """Initialize the repository with an active SQLAlchemy database session.

        Args:
            session: Active SQLAlchemy 2.0 database session.
        """
        self._session: Session = session

    def create_provider(self, provider: Provider) -> Provider:
        """Persist a new Provider entity to the database.

        Args:
            provider: Uncommitted Provider ORM instance.

        Returns:
            Provider: The persisted and refreshed Provider entity.

        Raises:
            DuplicateProviderError: If unique name or endpoint constraints are violated.
            ProviderRepositoryError: For general database access issues.
        """
        try:
            self._session.add(provider)
            self._session.commit()
            self._session.refresh(provider)
            logger.info("Successfully created provider '%s' (ID: %s)", provider.name, provider.id)
            return provider
        except IntegrityError as exc:
            self._session.rollback()
            logger.error(
                "Integrity conflict during provider creation for '%s': %s",
                provider.name,
                exc,
                exc_info=True,
            )
            raise DuplicateProviderError(
                f"Provider with name '{provider.name}' or endpoint '{provider.endpoint}' already exists."
            ) from exc
        except DBAPIError as exc:
            self._session.rollback()
            logger.error(
                "Database error during provider creation for '%s': %s",
                provider.name,
                exc,
                exc_info=True,
            )
            raise ProviderRepositoryError("Failed to create provider in database.") from exc

    def update_provider(self, provider_id: str, update_data: dict[str, Any]) -> Provider:
        """Update fields on an existing Provider entity.

        Args:
            provider_id: UUID string of target provider.
            update_data: Key-value dictionary of attributes to update.

        Returns:
            Provider: The updated and refreshed Provider entity.

        Raises:
            ProviderNotFoundError: If no active provider matches the ID.
            DuplicateProviderError: If updated unique fields conflict with existing records.
            ProviderRepositoryError: For general database access issues.
        """
        provider = self.get_provider_by_id(provider_id)
        try:
            for key, value in update_data.items():
                if hasattr(provider, key) and value is not None:
                    setattr(provider, key, value)

            self._session.commit()
            self._session.refresh(provider)
            logger.info("Successfully updated provider ID: %s", provider_id)
            return provider
        except IntegrityError as exc:
            self._session.rollback()
            logger.error(
                "Integrity conflict during update for provider ID %s: %s",
                provider_id,
                exc,
                exc_info=True,
            )
            raise DuplicateProviderError("Provider name or endpoint conflict during update.") from exc
        except DBAPIError as exc:
            self._session.rollback()
            logger.error(
                "Database error during update for provider ID %s: %s",
                provider_id,
                exc,
                exc_info=True,
            )
            raise ProviderRepositoryError("Failed to update provider in database.") from exc

    def get_provider_by_id(self, provider_id: str) -> Provider:
        """Retrieve a single active Provider entity by its unique ID.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            Provider: Matching active Provider entity.

        Raises:
            ProviderNotFoundError: If no active provider record is found.
        """
        stmt = (
            select(Provider)
            .options(joinedload(Provider.capabilities))
            .where(
                Provider.id == provider_id,
                Provider.is_deleted == False,  # noqa: E712
            )
        )
        provider = self._session.scalar(stmt)
        if provider is None:
            logger.error("Provider not found with ID: %s", provider_id)
            raise ProviderNotFoundError(f"Provider with ID '{provider_id}' not found.")
        return provider

    def get_provider_by_name(self, name: str) -> Provider:
        """Retrieve an active Provider entity by its unique name.

        Args:
            name: Human-readable name identifier.

        Returns:
            Provider: Matching active Provider entity.

        Raises:
            ProviderNotFoundError: If no active provider matches the name.
        """
        stmt = (
            select(Provider)
            .options(joinedload(Provider.capabilities))
            .where(
                func.lower(Provider.name) == name.lower(),
                Provider.is_deleted == False,  # noqa: E712
            )
        )
        provider = self._session.scalar(stmt)
        if provider is None:
            logger.error("Provider not found with name: %s", name)
            raise ProviderNotFoundError(f"Provider with name '{name}' not found.")
        return provider

    def get_provider_by_endpoint(self, endpoint: str) -> Provider:
        """Retrieve an active Provider entity by its unique API endpoint URL.

        Args:
            endpoint: URL string of endpoint.

        Returns:
            Provider: Matching active Provider entity.

        Raises:
            ProviderNotFoundError: If no active provider matches the endpoint.
        """
        stmt = (
            select(Provider)
            .options(joinedload(Provider.capabilities))
            .where(
                Provider.endpoint == endpoint,
                Provider.is_deleted == False,  # noqa: E712
            )
        )
        provider = self._session.scalar(stmt)
        if provider is None:
            logger.error("Provider not found with endpoint: %s", endpoint)
            raise ProviderNotFoundError(f"Provider with endpoint '{endpoint}' not found.")
        return provider

    def list_providers(self, limit: int = 20, offset: int = 0) -> Sequence[Provider]:
        """Retrieve a paginated collection of active providers ordered by trust score.

        Args:
            limit: Maximum items to return per page.
            offset: Offset start index.

        Returns:
            Sequence[Provider]: Collection of providers sorted by trust_score descending.
        """
        stmt = (
            select(Provider)
            .options(joinedload(Provider.capabilities))
            .where(Provider.is_deleted == False)  # noqa: E712
            .order_by(Provider.trust_score.desc())
            .offset(offset)
            .limit(limit)
        )
        return self._session.scalars(stmt).unique().all()

    def search_providers(
        self,
        name: Optional[str] = None,
        provider_type: Optional[str] = None,
        category: Optional[str] = None,
        min_trust_score: Optional[float] = None,
        max_price: Optional[float] = None,
        available_only: bool = True,
        limit: int = 20,
        offset: int = 0,
    ) -> Sequence[Provider]:
        """Dynamically construct and execute filtered query against provider entities.

        Args:
            name: Optional substring match on provider name.
            provider_type: Optional filter for engine type.
            category: Optional filter for capability category domain.
            min_trust_score: Minimum threshold for trust score.
            max_price: Maximum threshold for unit execution price.
            available_only: If True, restricts query to available providers.
            limit: Maximum records to return.
            offset: Offset query start index.

        Returns:
            Sequence[Provider]: Collection of matching Provider entities.
        """
        stmt = select(Provider).options(joinedload(Provider.capabilities))

        if category:
            stmt = stmt.join(Provider.capabilities).where(
                func.lower(Capability.category) == category.lower(),
                Capability.is_deleted == False,  # noqa: E712
            )

        stmt = stmt.where(Provider.is_deleted == False)  # noqa: E712

        if name:
            stmt = stmt.where(Provider.name.ilike(f"%{name}%"))
        if provider_type:
            stmt = stmt.where(func.lower(Provider.provider_type) == provider_type.lower())
        if min_trust_score is not None:
            stmt = stmt.where(Provider.trust_score >= min_trust_score)
        if max_price is not None:
            stmt = stmt.where(Provider.price <= max_price)
        if available_only:
            stmt = stmt.where(Provider.availability == True)  # noqa: E712

        stmt = stmt.order_by(Provider.trust_score.desc()).offset(offset).limit(limit)

        logger.info("Searching providers with dynamic filter criteria")
        return self._session.scalars(stmt).unique().all()

    def increment_request_count(self, provider_id: str) -> Provider:
        """Increment cumulative total request count for a provider by 1.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            Provider: Updated Provider entity.
        """
        provider = self.get_provider_by_id(provider_id)
        try:
            provider.total_requests += 1
            self._session.commit()
            self._session.refresh(provider)
            return provider
        except DBAPIError as exc:
            self._session.rollback()
            logger.error("Failed incrementing request count for provider %s: %s", provider_id, exc)
            raise ProviderRepositoryError("Failed to increment request count.") from exc

    def increment_success_count(self, provider_id: str) -> Provider:
        """Increment cumulative successful request count for a provider by 1.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            Provider: Updated Provider entity.
        """
        provider = self.get_provider_by_id(provider_id)
        try:
            provider.successful_requests += 1
            self._session.commit()
            self._session.refresh(provider)
            return provider
        except DBAPIError as exc:
            self._session.rollback()
            logger.error("Failed incrementing success count for provider %s: %s", provider_id, exc)
            raise ProviderRepositoryError("Failed to increment success count.") from exc

    def update_average_latency(self, provider_id: str, new_latency_ms: int) -> Provider:
        """Maintain rolling average recorded latency for a provider.

        Calculates rolling mean using cumulative total_requests context.

        Args:
            provider_id: UUID string of target provider.
            new_latency_ms: Newly recorded latency observation in milliseconds.

        Returns:
            Provider: Updated Provider entity.
        """
        provider = self.get_provider_by_id(provider_id)
        try:
            if provider.latency_ms is None or provider.total_requests <= 1:
                provider.latency_ms = new_latency_ms
            else:
                n = provider.total_requests
                provider.latency_ms = int(
                    ((provider.latency_ms * (n - 1)) + new_latency_ms) / n
                )
            self._session.commit()
            self._session.refresh(provider)
            return provider
        except DBAPIError as exc:
            self._session.rollback()
            logger.error("Failed updating latency for provider %s: %s", provider_id, exc)
            raise ProviderRepositoryError("Failed to update average latency.") from exc

    def update_average_rating(self, provider_id: str, new_rating: float) -> Provider:
        """Maintain rolling average rating score for a provider.

        Args:
            provider_id: UUID string of target provider.
            new_rating: Newly submitted feedback rating value (1.0 to 5.0).

        Returns:
            Provider: Updated Provider entity.
        """
        provider = self.get_provider_by_id(provider_id)
        try:
            if provider.total_requests <= 1:
                provider.average_rating = round(new_rating, 2)
            else:
                n = provider.total_requests
                current_avg = provider.average_rating
                updated_avg = ((current_avg * (n - 1)) + new_rating) / n
                provider.average_rating = round(updated_avg, 2)

            self._session.commit()
            self._session.refresh(provider)
            return provider
        except DBAPIError as exc:
            self._session.rollback()
            logger.error("Failed updating average rating for provider %s: %s", provider_id, exc)
            raise ProviderRepositoryError("Failed to update average rating.") from exc

    def update_trust_score(self, provider_id: str, trust_score: float) -> Provider:
        """Explicitly update calculated trust score for a provider.

        Args:
            provider_id: UUID string of target provider.
            trust_score: Target calculated trust rating (0.0 to 100.0).

        Returns:
            Provider: Updated Provider entity.
        """
        provider = self.get_provider_by_id(provider_id)
        try:
            provider.trust_score = round(max(0.0, min(100.0, trust_score)), 2)
            self._session.commit()
            self._session.refresh(provider)
            logger.info("Updated trust score for provider ID %s to %.2f", provider_id, trust_score)
            return provider
        except DBAPIError as exc:
            self._session.rollback()
            logger.error("Failed updating trust score for provider %s: %s", provider_id, exc)
            raise ProviderRepositoryError("Failed to update trust score.") from exc

    def set_online(self, provider_id: str) -> Provider:
        """Set operational state of provider to available/online.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            Provider: Updated Provider entity.
        """
        return self.update_provider(provider_id, {"availability": True})

    def set_offline(self, provider_id: str) -> Provider:
        """Set operational state of provider to unavailable/offline.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            Provider: Updated Provider entity.
        """
        return self.update_provider(provider_id, {"availability": False})

    def soft_delete(self, provider_id: str) -> bool:
        """Perform a soft deletion on a Provider record and update timestamp.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            bool: True if soft deletion was committed successfully.
        """
        provider = self.get_provider_by_id(provider_id)
        try:
            provider.is_deleted = True
            provider.deleted_at = _utc_now()
            self._session.commit()
            logger.info("Soft-deleted provider ID: %s", provider_id)
            return True
        except DBAPIError as exc:
            self._session.rollback()
            logger.error("Failed soft deletion for provider %s: %s", provider_id, exc)
            raise ProviderRepositoryError("Failed to soft-delete provider.") from exc

    def provider_exists(self, provider_id: str) -> bool:
        """Check if an active provider exists matching the provided ID.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            bool: True if matching active provider exists, False otherwise.
        """
        stmt = select(func.count(Provider.id)).where(
            Provider.id == provider_id,
            Provider.is_deleted == False,  # noqa: E712
        )
        return (self._session.scalar(stmt) or 0) > 0

    def count_providers(self) -> int:
        """Count total active provider records in the database.

        Returns:
            int: Active provider count.
        """
        stmt = select(func.count(Provider.id)).where(Provider.is_deleted == False)  # noqa: E712
        return self._session.scalar(stmt) or 0

    def count_online(self) -> int:
        """Count active providers currently marked available/online.

        Returns:
            int: Available provider count.
        """
        stmt = select(func.count(Provider.id)).where(
            Provider.is_deleted == False,  # noqa: E712
            Provider.availability == True,  # noqa: E712
        )
        return self._session.scalar(stmt) or 0

    def count_offline(self) -> int:
        """Count active providers currently marked unavailable/offline.

        Returns:
            int: Unavailable provider count.
        """
        stmt = select(func.count(Provider.id)).where(
            Provider.is_deleted == False,  # noqa: E712
            Provider.availability == False,  # noqa: E712
        )
        return self._session.scalar(stmt) or 0


__all__ = [
    "DuplicateProviderError",
    "ProviderNotFoundError",
    "ProviderRepository",
    "ProviderRepositoryError",
]