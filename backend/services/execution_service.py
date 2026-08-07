from provider_adapters.factory import ProviderFactory


class ExecutionService:
    """
    Executes the selected provider.
    """

    async def execute(
        self,
        provider_type: str,
        user_request: str,
        payload: dict | None = None,
    ):
        adapter = ProviderFactory.get_adapter(provider_type)

        return await adapter.execute(
            user_request=user_request,
            payload=payload,
        )