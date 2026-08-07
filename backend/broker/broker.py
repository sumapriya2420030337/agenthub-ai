from broker.constraint_extractor import ConstraintExtractor
from broker.decision_engine import ProviderRankingEngine
from broker.explanation_engine import ExplanationEngine
from broker.intent_extractor import IntentExtractor
from broker.registry_service_client import RegistryServiceClient


class Broker:
    """
    Main AI Broker responsible for selecting
    the best provider.
    """

    def __init__(self):
        self.intent_extractor = IntentExtractor()
        self.constraint_extractor = ConstraintExtractor()
        self.registry_client = RegistryServiceClient()
        self.ranking_engine = ProviderRankingEngine()
        self.explanation_engine = ExplanationEngine()

    async def recommend(self, user_request: str) -> dict:

        intent = self.intent_extractor.extract(user_request)

        constraints = self.constraint_extractor.extract(user_request)

        providers = await self.registry_client.search_providers(
            task=intent["task"],
            input_type=intent.get("input_type"),
        )

        ranked = self.ranking_engine.get_top_providers(providers)

        recommendations = [
            self.explanation_engine.explain(provider)
            for provider in ranked
        ]

        return {
            "intent": intent,
            "constraints": constraints,
            "recommendations": recommendations,
        }