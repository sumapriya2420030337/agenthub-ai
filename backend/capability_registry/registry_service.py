"""Registry Service Module for AgentHub AI.

This module contains the primary business logic layer for the Capability Registry.
It orchestrates provider registration, capability publishing, dynamic discovery,
provider manifest generation, feedback processing, trust score re-calculation,
and analytical telemetry by delegating persistence operations strictly to the underlying
repository layer.
"""

import logging
from typing import Any, Optional, Sequence

from models.provider import Provider
from repository.capability_repository import CapabilityRepository
from repository.feedback_repository import FeedbackRepository
from repository.provider_repository import ProviderRepository
from repository.stats_repository import StatsRepository

logger: logging.Logger = logging.getLogger(__name__)


class RegistryServiceError(Exception):
    """Base exception for RegistryService operations."""

    pass


class RegistryService:
    """Business service orchestrating registry operations across domain repositories."""

    def __init__(
        self,
        provider_repo: ProviderRepository,
        capability_repo: CapabilityRepository,
        feedback_repo: FeedbackRepository,
        stats_repo: StatsRepository,
    ) -> None:
        """Initialize RegistryService with injected repository dependencies.

        Args:
            provider_repo: Repository for Provider database operations.
            capability_repo: Repository for Capability database operations.
            feedback_repo: Repository for Feedback database operations.
            stats_repo: Repository for registry analytics and metrics.
        """
        self._provider_repo: ProviderRepository = provider_repo
        self._capability_repo: CapabilityRepository = capability_repo
        self._feedback_repo: FeedbackRepository = feedback_repo
        self._stats_repo: StatsRepository = stats_repo

    def register_provider(
        self,
        provider_data: dict[str, Any],
        capabilities_data: Optional[list[dict[str, Any]]] = None,
    ) -> Provider:
        """Register a new AI Service Provider and publish its advertised capabilities.

        Args:
            provider_data: Attributes required to construct a Provider entity.
            capabilities_data: Optional list of capability specification dictionaries.

        Returns:
            Provider: The fully registered Provider instance with populated capabilities.

        Raises:
            RegistryServiceError: If provider or capability creation fails.
        """
        logger.info("Registering provider: %s", provider_data.get("name"))
        provider_entity = Provider(**provider_data)
        created_provider = self._provider_repo.create_provider(provider_entity)

        if capabilities_data:
            for cap_item in capabilities_data:
                cap_payload = dict(cap_item)
                cap_payload["provider_id"] = created_provider.id
                self._capability_repo.create_capability(cap_payload)

        return self._provider_repo.get_provider_by_id(created_provider.id)

    def update_provider(
        self,
        provider_id: str,
        update_data: dict[str, Any],
    ) -> Provider:
        """Update metadata attributes for an existing Provider.

        Args:
            provider_id: UUID string of target provider.
            update_data: Attribute values to update.

        Returns:
            Provider: The updated Provider entity.
        """
        logger.info("Updating provider ID: %s", provider_id)
        return self._provider_repo.update_provider(provider_id, update_data)

    def delete_provider(self, provider_id: str) -> bool:
        """Perform a soft deletion on a Provider entity.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            bool: True if soft deletion was successful.
        """
        logger.info("Soft deleting provider ID: %s", provider_id)
        return self._provider_repo.soft_delete(provider_id)

    def get_provider(self, provider_id: str) -> Provider:
        """Fetch a single Provider entity by ID.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            Provider: Matching active Provider entity.
        """
        return self._provider_repo.get_provider_by_id(provider_id)

    def list_providers(self, limit: int = 20, offset: int = 0) -> Sequence[Provider]:
        """Fetch a paginated collection of active providers ordered by trust score.

        Args:
            limit: Maximum items per page.
            offset: Page offset index.

        Returns:
            Sequence[Provider]: Collection of Provider entities.
        """
        return self._provider_repo.list_providers(limit=limit, offset=offset)

    def search_by_capability(
        self,
        task: Optional[str] = None,
        input_type: Optional[str] = None,
        output_type: Optional[str] = None,
        language: Optional[str] = None,
        budget: Optional[float] = None,
        min_trust_score: Optional[float] = None,
    ) -> list[dict[str, Any]]:
        """Discover active operational providers offering matching capabilities.

        Used directly by AI Broker to match prompt execution constraints.

        Args:
            task: Standardized capability identifier (e.g. 'translation', 'ocr').
            input_type: Input MIME/format constraint (e.g. 'pdf').
            output_type: Output MIME/format constraint (e.g. 'json').
            language: Language constraint (e.g. 'English').
            budget: Maximum unit execution cost constraint.
            min_trust_score: Minimum trust score requirement.

        Returns:
            list[dict[str, Any]]: Candidate recommendations containing matching capabilities and providers.
        """
        logger.info("Executing capability discovery for task='%s', language='%s'", task, language)
        matching_capabilities = self._capability_repo.find_matching_capabilities(
            task=task,
            input_type=input_type,
            output_type=output_type,
            language=language,
        )

        candidates: list[dict[str, Any]] = []
        seen_provider_ids: set[str] = set()

        for cap in matching_capabilities:
            provider = cap.provider
            if not provider or provider.id in seen_provider_ids:
                continue

            if budget is not None and float(provider.price) > budget:
                continue

            if min_trust_score is not None and provider.trust_score < min_trust_score:
                continue

            seen_provider_ids.add(provider.id)
            candidates.append(
                {
                    "provider": provider.to_dict(),
                    "matched_capability": cap.to_dict(),
                    "calculated_price": float(provider.price) * cap.price_modifier,
                }
            )

        # Sort candidate recommendations by trust score descending
        candidates.sort(key=lambda item: item["provider"]["trust_score"], reverse=True)
        return candidates

    def get_provider_manifest(self, provider_id: str) -> dict[str, Any]:
        """Generate a complete operational manifest for a specific provider.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            dict[str, Any]: Structured dictionary payload detailing provider specifications and capabilities.
        """
        provider = self._provider_repo.get_provider_by_id(provider_id)
        capabilities = self._capability_repo.get_by_provider(provider_id)

        return {
            "provider_id": provider.id,
            "name": provider.name,
            "provider_type": provider.provider_type,
            "endpoint": provider.endpoint,
            "wallet_address": provider.wallet_address,
            "version": provider.version,
            "availability": provider.availability,
            "status": provider.status,
            "trust_score": provider.trust_score,
            "average_rating": provider.average_rating,
            "price": float(provider.price),
            "currency": provider.currency,
            "latency_ms": provider.latency_ms,
            "success_rate": provider.success_rate,
            "capabilities": [cap.to_dict() for cap in capabilities],
        }

    def get_provider_statistics(self, provider_id: str) -> dict[str, Any]:
        """Aggregate performance and execution statistics for a specific provider.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            dict[str, Any]: Performance and usage statistics payload.
        """
        provider = self._provider_repo.get_provider_by_id(provider_id)
        avg_rating = self._feedback_repo.average_rating(provider_id)
        rec_rate = self._feedback_repo.recommendation_rate(provider_id)
        pos_count = self._feedback_repo.positive_feedback_count(provider_id)
        neg_count = self._feedback_repo.negative_feedback_count(provider_id)
        telemetry_latency = self._feedback_repo.average_execution_latency(provider_id)
        telemetry_success_rate = self._feedback_repo.execution_success_rate(provider_id)

        return {
            "provider_id": provider.id,
            "total_requests": provider.total_requests,
            "successful_requests": provider.successful_requests,
            "success_rate": provider.success_rate,
            "average_rating": avg_rating,
            "recommendation_rate": rec_rate,
            "positive_feedback_count": pos_count,
            "negative_feedback_count": neg_count,
            "trust_score": provider.trust_score,
            "recorded_latency_ms": provider.latency_ms or telemetry_latency,
            "telemetry_success_rate": telemetry_success_rate,
        }

    def submit_feedback(self, feedback_data: dict[str, Any]) -> dict[str, Any]:
        """Record post-execution feedback and update the provider's rating and trust metrics.

        Args:
            feedback_data: Dictionary containing fields required for Feedback creation.

        Returns:
            dict[str, Any]: Created feedback dictionary along with updated trust summary.
        """
        provider_id: str = feedback_data["provider_id"]
        logger.info("Submitting execution feedback for provider ID: %s", provider_id)

        created_feedback = self._feedback_repo.create_feedback(feedback_data)

        # Update telemetry and rolling averages on provider entity
        self._provider_repo.increment_request_count(provider_id)
        if feedback_data.get("execution_success", True):
            self._provider_repo.increment_success_count(provider_id)

        if "execution_latency" in feedback_data and feedback_data["execution_latency"] is not None:
            self._provider_repo.update_average_latency(
                provider_id, int(feedback_data["execution_latency"])
            )

        # Recalculate average user rating
        new_avg_rating = self._feedback_repo.average_rating(provider_id)
        self._provider_repo.update_average_rating(provider_id, new_avg_rating)

        # Compute dynamic updated trust score (weighted combination of rating, success rate, recommendation)
        rec_rate = self._feedback_repo.recommendation_rate(provider_id)
        provider = self._provider_repo.get_provider_by_id(provider_id)

        # Trust algorithm: Rating weight 40%, Success rate weight 40%, Recommendation rate weight 20%
        rating_factor = (new_avg_rating / 5.0) * 100.0
        success_factor = provider.success_rate * 100.0
        rec_factor = rec_rate * 100.0
        calculated_trust = (rating_factor * 0.4) + (success_factor * 0.4) + (rec_factor * 0.2)

        updated_provider = self._provider_repo.update_trust_score(
            provider_id, round(calculated_trust, 2)
        )

        return {
            "feedback": created_feedback.to_dict(),
            "updated_trust_score": updated_provider.trust_score,
            "updated_average_rating": updated_provider.average_rating,
        }

    def get_dashboard_stats(self) -> dict[str, Any]:
        """Retrieve system-wide analytics summary for registry monitoring dashboards.

        Returns:
            dict[str, Any]: Consolidated registry stats payload.
        """
        return self._stats_repo.get_overview()


__all__ = [
    "RegistryService",
    "RegistryServiceError",
]