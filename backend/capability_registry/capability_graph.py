"""Capability Search Engine Module for AgentHub AI.

This module provides an advanced search, discovery, and candidate scoring engine
for capability resolution. It enables multi-criteria filtering, basic keyword/semantic
similarity matching, custom ranking (balancing trust score, response latency, and price),
and category grouping by delegating underlying data lookups to the CapabilityRepository.
"""

import logging
import re
from typing import Any, Optional, Sequence

from models.capability import Capability
from repository.capability_repository import CapabilityRepository

logger: logging.Logger = logging.getLogger(__name__)


class CapabilitySearchEngine:
    """Advanced candidate search and ranking engine for capability discovery."""

    def __init__(self, capability_repo: CapabilityRepository) -> None:
        """Initialize the search engine with an injected CapabilityRepository.

        Args:
            capability_repo: Repository handling capability persistence queries.
        """
        self._capability_repo: CapabilityRepository = capability_repo

    def search(
        self,
        capability_name: Optional[str] = None,
        category: Optional[str] = None,
        language: Optional[str] = None,
        input_type: Optional[str] = None,
        output_type: Optional[str] = None,
        streaming_supported: Optional[bool] = None,
        batch_supported: Optional[bool] = None,
        max_budget: Optional[float] = None,
        min_trust_score: Optional[float] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Capability]:
        """Perform multi-criteria filtered search for matching capabilities.

        Args:
            capability_name: Target capability identifier (e.g., 'translation', 'ocr').
            category: High-level functional category (e.g., 'Document', 'Vision').
            language: Required natural or programming language (e.g., 'English').
            input_type: Required input format (e.g., 'pdf', 'image').
            output_type: Required output format (e.g., 'json', 'text').
            streaming_supported: Restrict to streaming capabilities if True.
            batch_supported: Restrict to batch-capable capabilities if True.
            max_budget: Upper limit for calculated execution cost per invocation.
            min_trust_score: Minimum trust rating threshold for provider.
            skip: Page offset index.
            limit: Maximum items to return.

        Returns:
            list[Capability]: List of matching capabilities meeting all filter criteria.
        """
        # Fetch matching candidates using repository search abstraction
        candidates = list(
            self._capability_repo.search_capabilities(
                capability_name=capability_name,
                category=category,
                language=language,
                streaming_supported=streaming_supported,
                batch_supported=batch_supported,
                skip=0,
                limit=500,  # Retrieve candidate pool before in-memory pricing/trust filtering
            )
        )

        filtered_results: list[Capability] = []

        for cap in candidates:
            # Validate input/output formats using entity helper
            if not cap.matches_requirements(
                input_type=input_type,
                output_type=output_type,
                language=language,
            ):
                continue

            provider = cap.provider
            if not provider or not provider.availability or provider.is_deleted:
                continue

            # Evaluate budget constraints
            calculated_price = float(provider.price) * cap.price_modifier
            if max_budget is not None and calculated_price > max_budget:
                continue

            # Evaluate provider trust rating constraints
            if min_trust_score is not None and provider.trust_score < min_trust_score:
                continue

            filtered_results.append(cap)

        logger.info("Search query yielded %d candidate capabilities", len(filtered_results))
        return filtered_results[skip : skip + limit]

    def semantic_search(
        self,
        query_text: str,
        skip: int = 0,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """Perform keyword-based similarity matching across capability metadata without ML models.

        Computes token overlap relevance scores against capability names, categories,
        and descriptions.

        Args:
            query_text: Free-text search query or prompt string.
            skip: Page offset index.
            limit: Maximum items to return.

        Returns:
            list[dict[str, Any]]: List of dictionary payloads containing capability and relevance score.
        """
        query_tokens = set(re.findall(r"\w+", query_text.lower()))
        if not query_tokens:
            return []

        all_capabilities = self._capability_repo.list_capabilities(skip=0, limit=500)
        scored_results: list[dict[str, Any]] = []

        for cap in all_capabilities:
            provider = cap.provider
            if not provider or not provider.availability or provider.is_deleted:
                continue

            # Build document token set from capability fields
            doc_text = f"{cap.capability_name} {cap.category} {cap.description or ''}"
            doc_tokens = set(re.findall(r"\w+", doc_text.lower()))

            overlap = query_tokens.intersection(doc_tokens)
            if not overlap:
                continue

            # Calculate Jaccard similarity score
            score = len(overlap) / len(query_tokens.union(doc_tokens))
            scored_results.append(
                {
                    "capability": cap,
                    "relevance_score": round(score, 4),
                }
            )

        scored_results.sort(key=lambda item: item["relevance_score"], reverse=True)
        logger.info("Keyword similarity search returned %d matches", len(scored_results))
        return scored_results[skip : skip + limit]

    def rank_results(
        self,
        capabilities: Sequence[Capability],
        strategy: str = "balanced",
    ) -> list[Capability]:
        """Sort and rank a collection of capabilities according to specified optimization goals.

        Args:
            capabilities: Sequence of capability candidates to rank.
            strategy: Ranking algorithm strategy ('trust', 'latency', 'price', 'balanced').

        Returns:
            list[Capability]: Re-ordered list of capabilities.
        """
        caps_list = list(capabilities)

        if strategy == "trust":
            caps_list.sort(
                key=lambda c: c.provider.trust_score if c.provider else 0.0,
                reverse=True,
            )
        elif strategy == "price":
            caps_list.sort(
                key=lambda c: (float(c.provider.price) * c.price_modifier) if c.provider else 0.0
            )
        elif strategy == "latency":
            caps_list.sort(
                key=lambda c: (c.provider.latency_ms or 999999) if c.provider else 999999
            )
        else:  # 'balanced' default composite score
            def composite_score(cap: Capability) -> float:
                if not cap.provider:
                    return 0.0
                trust = cap.provider.trust_score  # 0 to 100
                latency = cap.provider.latency_ms or 1000  # ms
                price = float(cap.provider.price) * cap.price_modifier

                # Higher trust is better, lower latency & price are better
                latency_factor = max(0.0, 100.0 - (latency / 10.0))
                price_factor = max(0.0, 100.0 - (price * 10.0))
                return (trust * 0.5) + (latency_factor * 0.3) + (price_factor * 0.2)

            caps_list.sort(key=composite_score, reverse=True)

        return caps_list

    def group_by_category(
        self, capabilities: Sequence[Capability]
    ) -> dict[str, list[Capability]]:
        """Group a collection of capabilities by their functional category domain.

        Args:
            capabilities: Sequence of capabilities to categorize.

        Returns:
            dict[str, list[Capability]]: Dictionary mapping category names to capability lists.
        """
        grouped: dict[str, list[Capability]] = {}
        for cap in capabilities:
            category_key = cap.category or "Uncategorized"
            grouped.setdefault(category_key, []).append(cap)
        return grouped


__all__ = ["CapabilitySearchEngine"]