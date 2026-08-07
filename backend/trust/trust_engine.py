"""Trust Engine Module for AgentHub AI.

This module provides the central `TrustEngine` service that orchestrates dynamic trust score
re-computations across service providers. It interacts exclusively with domain repositories
(`ProviderRepository`, `FeedbackRepository`) and delegates pure calculations to the
`TrustScoreCalculator`.
"""

import logging
from typing import Any, Optional, Sequence

from models.provider import Provider
from repository.feedback_repository import FeedbackRepository
from repository.provider_repository import ProviderRepository
from trust.score import TrustMetrics, TrustScoreCalculator

logger: logging.Logger = logging.getLogger(__name__)


class TrustEngineError(Exception):
    """Base exception for TrustEngine operations."""

    pass


class TrustEngine:
    """Orchestrator for computing, updating, and evaluating provider trust scores."""

    def __init__(
        self,
        provider_repo: ProviderRepository,
        feedback_repo: FeedbackRepository,
        calculator: Optional[TrustScoreCalculator] = None,
    ) -> None:
        """Initialize TrustEngine with injected repository dependencies and calculator instance.

        Args:
            provider_repo: Repository for Provider entity database operations.
            feedback_repo: Repository for Feedback entity database operations.
            calculator: Optional instance of TrustScoreCalculator (defaults to new instance).
        """
        self._provider_repo: ProviderRepository = provider_repo
        self._feedback_repo: FeedbackRepository = feedback_repo
        self._calculator: TrustScoreCalculator = calculator or TrustScoreCalculator()

    def recalculate_provider_score(self, provider_id: str) -> Provider:
        """Fetch provider metrics, compute updated trust score, and persist the score.

        Workflow:
            1. Fetch Provider entity from ProviderRepository.
            2. Retrieve telemetry & feedback metrics (average rating, success rate, latency).
            3. Construct an immutable TrustMetrics object.
            4. Calculate updated trust score via TrustScoreCalculator.
            5. Persist the updated score using ProviderRepository.
            6. Return the updated Provider entity.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            Provider: Updated Provider domain entity with refreshed trust score.

        Raises:
            TrustEngineError: If provider lookup or score calculation fails.
        """
        logger.info("Initiating trust score recalculation for provider ID: %s", provider_id)

        provider = self._provider_repo.get_provider_by_id(provider_id)

        # Retrieve aggregated feedback telemetry
        avg_rating = self._feedback_repo.average_rating(provider_id)
        telemetry_success_rate = self._feedback_repo.execution_success_rate(provider_id)
        recorded_latency = self._feedback_repo.average_execution_latency(provider_id)

        # Combine feedback telemetry with ORM model historical metrics
        effective_success_rate = (
            provider.success_rate
            if provider.total_requests > 0
            else telemetry_success_rate
        )
        effective_latency = (
            float(provider.latency_ms)
            if provider.latency_ms is not None
            else (recorded_latency if recorded_latency is not None else 200.0)
        )

        metrics = TrustMetrics(
            average_rating=avg_rating,
            success_rate=effective_success_rate,
            average_latency=effective_latency,
            total_requests=provider.total_requests,
            availability=provider.availability,
        )

        new_trust_score = self._calculator.calculate(metrics)

        updated_provider = self._provider_repo.update_trust_score(
            provider_id=provider_id,
            trust_score=new_trust_score,
        )

        logger.info(
            "Recalculated trust score for provider '%s' (ID: %s): %.2f",
            updated_provider.name,
            provider_id,
            updated_provider.trust_score,
        )
        return updated_provider

    def bulk_recalculate(self, batch_size: int = 100) -> dict[str, Any]:
        """Perform trust score recalculation across all active providers in batches.

        Args:
            batch_size: Maximum provider entities to process per iteration.

        Returns:
            dict[str, Any]: Execution summary containing processed count and success status.
        """
        logger.info("Starting bulk trust score recalculation across active providers")
        offset = 0
        total_processed = 0
        failed_ids: list[str] = []

        while True:
            providers = self._provider_repo.list_providers(limit=batch_size, offset=offset)
            if not providers:
                break

            for provider in providers:
                try:
                    self.recalculate_provider_score(provider.id)
                    total_processed += 1
                except Exception as exc:
                    logger.error(
                        "Failed recalculating trust score for provider ID %s: %s",
                        provider.id,
                        exc,
                        exc_info=True,
                    )
                    failed_ids.append(provider.id)

            offset += batch_size

        logger.info("Bulk trust score recalculation completed. Processed: %d", total_processed)
        return {
            "processed_count": total_processed,
            "failed_count": len(failed_ids),
            "failed_provider_ids": failed_ids,
        }

    def get_trust_summary(self, provider_id: str) -> dict[str, Any]:
        """Retrieve a consolidated trust and rating summary for a provider.

        Args:
            provider_id: UUID string of target provider.

        Returns:
            dict[str, Any]: Summary dictionary containing trust metrics and score.
        """
        provider = self._provider_repo.get_provider_by_id(provider_id)
        avg_rating = self._feedback_repo.average_rating(provider_id)
        rec_rate = self._feedback_repo.recommendation_rate(provider_id)
        recorded_latency = self._feedback_repo.average_execution_latency(provider_id)

        return {
            "provider_id": provider.id,
            "provider_name": provider.name,
            "trust_score": provider.trust_score,
            "average_rating": avg_rating,
            "recommendation_rate": rec_rate,
            "success_rate": provider.success_rate,
            "total_requests": provider.total_requests,
            "latency_ms": provider.latency_ms or recorded_latency,
            "availability": provider.availability,
            "status": provider.status,
        }

    def top_trusted_providers(self, limit: int = 10) -> Sequence[Provider]:
        """Fetch the top active providers ordered by trust score descending.

        Args:
            limit: Maximum provider entities to return.

        Returns:
            Sequence[Provider]: Collection of top-ranked Provider entities.
        """
        return self._provider_repo.list_providers(limit=limit, offset=0)


__all__ = [
    "TrustEngine",
    "TrustEngineError",
]