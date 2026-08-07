from provider_adapters.base import ProviderAdapter


class LocalAdapter(ProviderAdapter):

    async def execute(
        self,
        user_request: str,
        payload: dict | None = None,
    ):
        raise NotImplementedError(
            "Local adapter is not implemented yet."
        )