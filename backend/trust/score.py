"""Trust Score Calculation Module for AgentHub AI.

This module provides pure, side-effect-free algorithms for calculating dynamic provider
trust scores. It normalizes qualitative user feedback, execution success rates, response
latency telemetry, operational availability, and historical request volume into a clamped,
weighted trust score between 0.00 and 100.00.
"""

from dataclasses import dataclass
import logging

logger: logging.Logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TrustMetrics:
    """Immutable data container encapsulating operational metrics required for trust evaluation.

    Attributes:
        average_rating (float): Mean user feedback rating score (1.0 to 5.0).
        success_rate (float): Proportion of successful executions to total executions (0.0 to 1.0).
        average_latency (float): Recorded mean execution latency in milliseconds.
        total_requests (int): Cumulative volume of processed requests.
        availability (bool): Operational state flag indicating current availability.
    """

    average_rating: float
    success_rate: float
    average_latency: float
    total_requests: int
    availability: bool


class TrustScoreCalculator:
    """Pure mathematical calculator computing composite trust scores for AI Providers."""

    # Category Weights
    RATING_WEIGHT: float = 0.40
    SUCCESS_RATE_WEIGHT: float = 0.30
    LATENCY_WEIGHT: float = 0.15
    AVAILABILITY_WEIGHT: float = 0.10
    EXPERIENCE_WEIGHT: float = 0.05

    @classmethod
    def normalize_rating(cls, rating: float) -> float:
        """Normalize a 1.0-5.0 user rating score to a 0.0-100.0 scale.

        Args:
            rating: Numerical user rating score.

        Returns:
            float: Normalized rating score between 0.0 and 100.0.
        """
        clamped_rating = max(1.0, min(5.0, rating))
        return ((clamped_rating - 1.0) / 4.0) * 100.0

    @classmethod
    def normalize_success_rate(cls, success_rate: float) -> float:
        """Normalize a 0.0-1.0 execution success rate ratio to a 0.0-100.0 scale.

        Args:
            success_rate: Execution success ratio.

        Returns:
            float: Normalized success rate score between 0.0 and 100.0.
        """
        clamped_rate = max(0.0, min(1.0, success_rate))
        return clamped_rate * 100.0

    @classmethod
    def normalize_latency(cls, latency_ms: float) -> float:
        """Map response latency in milliseconds to a normalized 0.0-100.0 score based on SLA thresholds.

        Thresholds:
            < 100 ms: 100.0
            100 ms - 300 ms: 90.0
            300 ms - 500 ms: 80.0
            500 ms - 1000 ms: 60.0
            > 1000 ms: 40.0

        Args:
            latency_ms: Recorded average latency in milliseconds.

        Returns:
            float: Normalized latency score.
        """
        if latency_ms < 100.0:
            return 100.0
        elif latency_ms < 300.0:
            return 90.0
        elif latency_ms < 500.0:
            return 80.0
        elif latency_ms < 1000.0:
            return 60.0
        else:
            return 40.0

    @classmethod
    def normalize_availability(cls, availability: bool) -> float:
        """Convert operational availability flag into a normalized score.

        Args:
            availability: Operational state flag.

        Returns:
            float: 100.0 if operational/available, 20.0 otherwise.
        """
        return 100.0 if availability else 20.0

    @classmethod
    def normalize_experience(cls, total_requests: int) -> float:
        """Map historical invocation volume to a normalized experience score.

        Thresholds:
            0 - 100 requests: 40.0
            101 - 500 requests: 70.0
            500+ requests: 100.0

        Args:
            total_requests: Cumulative total processed requests.

        Returns:
            float: Normalized experience score.
        """
        if total_requests <= 100:
            return 40.0
        elif total_requests <= 500:
            return 70.0
        else:
            return 100.0

    def calculate(self, metrics: TrustMetrics) -> float:
        """Calculate a composite, weighted trust score from operational provider metrics.

        Formula:
            Trust Score = (Rating * 40%) + (SuccessRate * 30%) + (Latency * 15%) +
                          (Availability * 10%) + (Experience * 5%)

        Args:
            metrics: Immutable operational metrics container.

        Returns:
            float: Clamped, rounded trust score between 0.00 and 100.00.
        """
        rating_score = self.normalize_rating(metrics.average_rating)
        success_score = self.normalize_success_rate(metrics.success_rate)
        latency_score = self.normalize_latency(metrics.average_latency)
        availability_score = self.normalize_availability(metrics.availability)
        experience_score = self.normalize_experience(metrics.total_requests)

        composite_score = (
            (rating_score * self.RATING_WEIGHT)
            + (success_score * self.SUCCESS_RATE_WEIGHT)
            + (latency_score * self.LATENCY_WEIGHT)
            + (availability_score * self.AVAILABILITY_WEIGHT)
            + (experience_score * self.EXPERIENCE_WEIGHT)
        )

        clamped_score = max(0.0, min(100.0, composite_score))
        final_score = round(clamped_score, 2)

        logger.debug(
            "Calculated trust score %.2f for metrics: rating=%.2f, success=%.2f, latency=%.2f, reqs=%d, avail=%s",
            final_score,
            metrics.average_rating,
            metrics.success_rate,
            metrics.average_latency,
            metrics.total_requests,
            metrics.availability,
        )
        return final_score


__all__ = [
    "TrustMetrics",
    "TrustScoreCalculator",
]