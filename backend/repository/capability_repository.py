"""Capability Repository Module for AgentHub AI.

This module encapsulates all persistence and query logic for Capability domain models
using SQLAlchemy 2.0. It provides data access methods for capability registration,
updates, soft-deletion, filtered lookups, paginated search, broker matching, and analytics.
"""

from collections import Counter
import logging
from typing import Any, Optional, Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from models.capability import Capability
from models.provider import Provider

logger: logging.Logger = logging.getLogger(__name__)


class CapabilityRepositoryError(Exception):
    """Base exception for CapabilityRepository operations."""

    pass


class CapabilityNotFoundError(CapabilityRepositoryError):
    """Raised when a requested Capability record cannot be found."""

    pass


class DuplicateCapabilityError(CapabilityRepositoryError):
    """Raised when registering a Capability that already exists for a provider."""

    pass


class CapabilityRepository:
    """Repository handling database operations for the Capability entity."""

    def __init__(self, session: Session) -> None:
        """Initialize the repository with an active SQLAlchemy database session.

        Args:
            session: Active SQLAlchemy 2.0 database session.
        """
        self._session: Session = session

    def create_capability(self, capability_data: dict[str, Any]) -> Capability:
        """Create and persist a new Capability record.

        Args:
            capability_data: Dictionary containing fields for Capability initialization.

        Returns:
            Capability: The newly created and committed Capability entity.

        Raises:
            DuplicateCapabilityError: If the provider already advertises this capability name.
        """
        provider_id: str = capability_data["provider_id"]
        capability_name: str = capability_data["capability_name"]

        # Check for existing active capability with the same name under this provider
        existing_stmt = select(Capability).where(
            Capability.provider_id == provider_id,
            Capability.capability_name == capability_name,
            Capability.is_deleted == False,  # noqa: E712
        )
        if self._session.scalar(existing_stmt) is not None:
            logger.warning(
                "Duplicate capability registration attempt: %s for provider %s",
                capability_name,
                provider_id,
            )
            raise DuplicateCapabilityError(
                f"Capability '{capability_name}' already exists for provider ID '{provider_id}'."
            )

        capability = Capability(**capability_data)
        self._session.add(capability)
        self._session.commit()
        self._session.refresh(capability)
        logger.info("Created capability %s (ID: %s)", capability.capability_name, capability.id)
        return capability

    def update_capability(
        self, capability_id: str, update_data: dict[str, Any]
    ) -> Capability:
        """Update an existing Capability entity.

        Args:
            capability_id: UUID string of target capability.
            update_data: Dictionary containing fields to update.

        Returns:
            Capability: The updated Capability entity.

        Raises:
            CapabilityNotFoundError: If no active capability matches the provided ID.
        """
        capability = self.get_by_id(capability_id)
        for key, value in update_data.items():
            if hasattr(capability, key) and value is not None:
                setattr(capability, key, value)

        self._session.commit()
        self._session.refresh(capability)
        logger.info("Updated capability ID: %s", capability_id)
        return capability

    def delete_capability(self, capability_id: str) -> bool:
        """Perform a soft deletion on a Capability record.

        Args:
            capability_id: UUID string of target capability.

        Returns:
            bool: True if soft deletion was successful.

        Raises:
            CapabilityNotFoundError: If no active capability matches the provided ID.
        """
        capability = self.get_by_id(capability_id)
        capability.is_deleted = True
        self._session.commit()
        logger.info("Soft-deleted capability ID: %s", capability_id)
        return True

    def get_by_id(self, capability_id: str) -> Capability:
        """Retrieve a Capability entity by its unique ID.

        Args:
            capability_id: UUID string of target capability.

        Returns:
            Capability: Matching active Capability entity.

        Raises:
            CapabilityNotFoundError: If no active record is found.
        """
        stmt = (
            select(Capability)
            .options(joinedload(Capability.provider))
            .where(
                Capability.id == capability_id,
                Capability.is_deleted == False,  # noqa: E712
            )
        )
        capability = self._session.scalar(stmt)
        if capability is None:
            logger.error("Capability not found with ID: %s", capability_id)
            raise CapabilityNotFoundError(f"Capability with ID '{capability_id}' not found.")
        return capability

    def get_by_provider(self, provider_id: str) -> Sequence[Capability]:
        """Fetch all active capabilities associated with a specific provider.

        Args:
            provider_id: UUID string of parent provider.

        Returns:
            Sequence[Capability]: List of matching capability records.
        """
        stmt = (
            select(Capability)
            .options(joinedload(Capability.provider))
            .where(
                Capability.provider_id == provider_id,
                Capability.is_deleted == False,  # noqa: E712
            )
        )
        return self._session.scalars(stmt).unique().all()

    def get_by_name(self, capability_name: str) -> Sequence[Capability]:
        """Fetch all active capabilities sharing a specific capability name across providers.

        Args:
            capability_name: Target capability identifier (e.g., 'translation').

        Returns:
            Sequence[Capability]: List of matching capabilities.
        """
        stmt = (
            select(Capability)
            .options(joinedload(Capability.provider))
            .where(
                func.lower(Capability.capability_name) == capability_name.lower(),
                Capability.is_deleted == False,  # noqa: E712
            )
        )
        return self._session.scalars(stmt).unique().all()

    def list_capabilities(self, skip: int = 0, limit: int = 20) -> Sequence[Capability]:
        """Retrieve a paginated collection of active capabilities.

        Args:
            skip: Offset start index.
            limit: Maximum items to return.

        Returns:
            Sequence[Capability]: List of capabilities.
        """
        stmt = (
            select(Capability)
            .options(joinedload(Capability.provider))
            .where(Capability.is_deleted == False)  # noqa: E712
            .offset(skip)
            .limit(limit)
        )
        return self._session.scalars(stmt).unique().all()

    def search_capabilities(
        self,
        capability_name: Optional[str] = None,
        category: Optional[str] = None,
        language: Optional[str] = None,
        streaming_supported: Optional[bool] = None,
        batch_supported: Optional[bool] = None,
        provider_id: Optional[str] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> Sequence[Capability]:
        """Execute dynamic database filtering across capability attributes.

        Args:
            capability_name: Optional capability name filter.
            category: Optional functional domain category filter.
            language: Optional supported language filter.
            streaming_supported: Optional streaming flag filter.
            batch_supported: Optional batch support flag filter.
            provider_id: Optional parent provider ID filter.
            skip: Offset start index.
            limit: Page size limit.

        Returns:
            Sequence[Capability]: Filtered list of capabilities.
        """
        stmt = (
            select(Capability)
            .options(joinedload(Capability.provider))
            .where(Capability.is_deleted == False)  # noqa: E712
        )

        if capability_name:
            stmt = stmt.where(
                func.lower(Capability.capability_name) == capability_name.lower()
            )
        if category:
            stmt = stmt.where(func.lower(Capability.category) == category.lower())
        if provider_id:
            stmt = stmt.where(Capability.provider_id == provider_id)
        if streaming_supported is not None:
            stmt = stmt.where(Capability.streaming_supported == streaming_supported)
        if batch_supported is not None:
            stmt = stmt.where(Capability.batch_supported == batch_supported)

        candidates = self._session.scalars(stmt).unique().all()

        # Perform JSON array containment check in Python for SQLite/Postgres portability
        if language:
            target_lang = language.lower()
            candidates = [
                cap
                for cap in candidates
                if any(target_lang == lang.lower() for lang in (cap.supported_languages or []))
            ]

        return candidates[skip : skip + limit]

    def find_matching_capabilities(
        self,
        task: Optional[str] = None,
        input_type: Optional[str] = None,
        output_type: Optional[str] = None,
        language: Optional[str] = None,
    ) -> list[Capability]:
        """Evaluate and discover capabilities matching broker execution requirements.

        Utilizes `Capability.matches_requirements()` on active provider capabilities
        where the associated provider is also operational and active.

        Args:
            task: Target capability/task name (e.g., 'translation', 'ocr').
            input_type: Required input format (e.g., 'pdf', 'image').
            output_type: Required output format (e.g., 'json', 'text').
            language: Required language constraint (e.g., 'English').

        Returns:
            list[Capability]: List of matching capabilities with joined Provider entities.
        """
        stmt = (
            select(Capability)
            .join(Capability.provider)
            .options(joinedload(Capability.provider))
            .where(
                Capability.is_deleted == False,  # noqa: E712
                Provider.is_deleted == False,  # noqa: E712
                Provider.availability == True,  # noqa: E712
            )
        )
        capabilities = self._session.scalars(stmt).unique().all()

        matching_capabilities = [
            cap
            for cap in capabilities
            if cap.matches_requirements(
                required_capability=task,
                required_input=input_type,
                required_output=output_type,
                required_language=language,
            )
        ]

        logger.info(
            "Capability broker match query yielded %d candidates for task='%s'",
            len(matching_capabilities),
            task,
        )
        return matching_capabilities

    def count_capabilities(self) -> int:
        """Count total active capability records in the registry.

        Returns:
            int: Active capabilities count.
        """
        stmt = select(func.count(Capability.id)).where(
            Capability.is_deleted == False  # noqa: E712
        )
        return self._session.scalar(stmt) or 0

    def count_by_category(self) -> dict[str, int]:
        """Aggregate total active capabilities grouped by category.

        Returns:
            dict[str, int]: Dictionary mapping category names to entity counts.
        """
        stmt = select(Capability.category, func.count(Capability.id)).where(
            Capability.is_deleted == False  # noqa: E712
        ).group_by(Capability.category)

        results = self._session.execute(stmt).all()
        return {category: count for category, count in results}


__all__ = [
    "CapabilityNotFoundError",
    "CapabilityRepository",
    "CapabilityRepositoryError",
    "DuplicateCapabilityError",
]