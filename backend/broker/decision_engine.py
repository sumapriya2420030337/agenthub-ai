from utils.constants import DEFAULT_RANKING_WEIGHTS


class ProviderRankingEngine:
    """
    Ranks providers based on configurable weights.

    Expected provider format:

    {
        "provider_id": "...",
        "provider_name": "...",
        "trust_score": 97,
        "price": 0.02,
        "latency": 120,
        "availability": 99.9
    }
    """

    def __init__(self, weights: dict | None = None):
        self.weights = weights or DEFAULT_RANKING_WEIGHTS

    def rank(self, providers: list[dict]) -> list[dict]:
        if not providers:
            return []

        max_price = max((p.get("price", 1) for p in providers), default=1)
        max_latency = max((p.get("latency", 1) for p in providers), default=1)

        ranked = []

        for provider in providers:

            trust = provider.get("trust_score", 0) / 100

            price = 1 - (
                provider.get("price", max_price) / max_price
                if max_price
                else 0
            )

            latency = 1 - (
                provider.get("latency", max_latency) / max_latency
                if max_latency
                else 0
            )

            availability = provider.get("availability", 0) / 100

            score = (
                trust * self.weights["trust"]
                + price * self.weights["price"]
                + latency * self.weights["latency"]
                + availability * self.weights["availability"]
            )
            provider = provider.copy()
            provider["score"] = round(score * 100, 2)

            ranked.append(provider)

        ranked.sort(
            key=lambda provider: provider["score"],
            reverse=True,
        )

        return ranked

    def get_best_provider(self, providers: list[dict]) -> dict | None:
        ranked = self.rank(providers)

        if not ranked:
            return None

        return ranked[0]

    def get_top_providers(
        self,
        providers: list[dict],
        limit: int = 3,
    ) -> list[dict]:
        return self.rank(providers)[:limit]