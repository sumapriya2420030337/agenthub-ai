from provider_adapters.base import ProviderAdapter
from services.ai_service import AIService


class GroqAdapter(ProviderAdapter):
    """
    Executes requests using the configured Groq model.
    """

    def __init__(self):
        self.ai_service = AIService()

    async def execute(
        self,
        user_request: str,
        payload: dict | None = None,
    ):

        system_prompt = (
            "You are an AI service provider. "
            "Answer the user's request accurately."
        )

        

    async def _execute_request(
        self,
        system_prompt: str,
        user_request: str,
    ):

        return self.ai_service.generate_text(
            system_prompt,
            user_request,
        )