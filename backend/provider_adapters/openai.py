from provider_adapters.base import ProviderAdapter


class OpenAIAdapter(ProviderAdapter):

    async def execute(
        self,
        user_request: str,
        payload: dict | None = None,
    ):
        raise NotImplementedError(
            "OpenAI adapter is not implemented yet."
        )