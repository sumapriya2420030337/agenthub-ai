from abc import ABC, abstractmethod
from typing import Any


class ProviderAdapter(ABC):
    """
    Base interface for all AI provider adapters.
    """

    @abstractmethod
    async def execute(
        self,
        user_request: str,
        payload: dict | None = None,
    ) -> Any:
        pass