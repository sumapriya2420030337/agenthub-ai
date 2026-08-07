from typing import Any

import httpx

from config import settings


class RegistryServiceClient:
    """
    Client for communicating with Backend B's Capability Registry.
    """

    def __init__(self):
        self.base_url = settings.REGISTRY_BASE_URL
        self.timeout = settings.REQUEST_TIMEOUT

    async def get_providers(self) -> list[dict[str, Any]]:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/providers"
                )

                response.raise_for_status()

                data = response.json()

                if not data.get("success"):
                    raise RuntimeError(data.get("message"))

                return data.get("data", [])

        except httpx.ConnectError:
            raise RuntimeError(
                "Capability Registry service is unavailable."
            )

        except httpx.TimeoutException:
            raise RuntimeError(
                "Capability Registry request timed out."
            )

    async def get_provider(
        self,
        provider_id: str,
    ) -> dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/providers/{provider_id}"
                )

                response.raise_for_status()

                data = response.json()

                if not data.get("success"):
                    raise RuntimeError(data.get("message"))

                return data.get("data", {})

        except httpx.ConnectError:
            raise RuntimeError(
                "Capability Registry service is unavailable."
            )

        except httpx.TimeoutException:
            raise RuntimeError(
                "Capability Registry request timed out."
            )

    async def search_providers(
        self,
        task: str,
        input_type: str | None = None,
    ) -> list[dict[str, Any]]:
        params = {
            "task": task,
        }

        if input_type:
            params["input_type"] = input_type

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/providers/search",
                    params=params,
                )

                response.raise_for_status()

                data = response.json()

                if not data.get("success"):
                    raise RuntimeError(data.get("message"))

                return data.get("data", [])

        except httpx.ConnectError:
            raise RuntimeError(
                "Capability Registry service is unavailable."
            )

        except httpx.TimeoutException:
            raise RuntimeError(
                "Capability Registry request timed out."
            )