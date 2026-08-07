from provider_adapters.groq import GroqAdapter
from provider_adapters.openai import OpenAIAdapter
from provider_adapters.local import LocalAdapter


class ProviderFactory:
    """
    Factory for creating provider adapters.
    """

    @staticmethod
    def get_adapter(provider_type: str):
        provider = provider_type.lower()

        if provider == "groq":
            return GroqAdapter()

        if provider == "openai":
            return OpenAIAdapter()

        if provider == "local":
            return LocalAdapter()

        raise ValueError(f"Unsupported provider: {provider_name}")