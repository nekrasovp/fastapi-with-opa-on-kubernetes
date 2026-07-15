from __future__ import annotations

from typing import Any

import httpx


class OPAUnavailableError(RuntimeError):
    """Raised when no trustworthy authorization decision can be obtained."""


class OPAAdapter:
    def __init__(
        self,
        opa_url: str,
        health_url: str,
        *,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.opa_url = opa_url
        self.health_url = health_url
        self.client = client or httpx.AsyncClient(timeout=2.0)

    async def check_permission(self, input_data: dict[str, Any]) -> bool:
        try:
            response = await self.client.post(
                self.opa_url,
                json={"input": input_data},
            )
            response.raise_for_status()
            payload = response.json()
        except (httpx.HTTPError, ValueError) as error:
            raise OPAUnavailableError(
                "OPA did not return a valid authorization decision"
            ) from error

        if not isinstance(payload, dict):
            raise OPAUnavailableError("OPA response must be a JSON object")

        result = payload.get("result")
        if not isinstance(result, dict) or not isinstance(result.get("allow"), bool):
            raise OPAUnavailableError("OPA response is missing a boolean result.allow")
        return result["allow"]

    async def is_ready(self) -> bool:
        try:
            response = await self.client.get(self.health_url)
            response.raise_for_status()
        except httpx.HTTPError:
            return False
        return True

    async def close(self) -> None:
        await self.client.aclose()
