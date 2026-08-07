class ExplanationEngine:
    """
    Generates human-readable explanations for why a provider
    was selected.
    """

    def explain(self, provider: dict) -> dict:
        reasons = []

        if provider.get("trust_score", 0) >= 90:
            reasons.append(
                f"High Trust Score ({provider['trust_score']})"
            )

        if provider.get("availability", 0) >= 99:
            reasons.append(
                f"High Availability ({provider['availability']}%)"
            )

        if provider.get("latency", 9999) <= 200:
            reasons.append(
                f"Low Latency ({provider['latency']} ms)"
            )

        if "price" in provider:
            reasons.append(
                f"Competitive Price (${provider['price']})"
            )

        capabilities = provider.get("capabilities", [])

        if capabilities:
            reasons.append(
                "Supports: " + ", ".join(capabilities)
            )

        return {
            "provider_id": provider.get("provider_id"),
            "provider_name": provider.get("provider_name"),
            "score": provider.get("score"),
            "reason": reasons,
        }