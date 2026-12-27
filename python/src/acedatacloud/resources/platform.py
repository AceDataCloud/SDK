"""Platform resources: applications, credentials, models, documents, and config."""

from __future__ import annotations

from typing import Any


class _Applications:
    def __init__(self, transport: Any) -> None:
        self._transport = transport

    def list(self, **params: Any) -> dict[str, Any]:
        return self._transport.request("GET", "/api/v1/applications/", params=params, platform=True)

    def create(self, *, service_id: str, **kwargs: Any) -> dict[str, Any]:
        body = {"service_id": service_id, **kwargs}
        return self._transport.request("POST", "/api/v1/applications/", json=body, platform=True)

    def get(self, application_id: str) -> dict[str, Any]:
        return self._transport.request("GET", f"/api/v1/applications/{application_id}/", platform=True)


class _AsyncApplications:
    def __init__(self, transport: Any) -> None:
        self._transport = transport

    async def list(self, **params: Any) -> dict[str, Any]:
        return await self._transport.request("GET", "/api/v1/applications/", params=params, platform=True)

    async def create(self, *, service_id: str, **kwargs: Any) -> dict[str, Any]:
        body = {"service_id": service_id, **kwargs}
        return await self._transport.request("POST", "/api/v1/applications/", json=body, platform=True)

    async def get(self, application_id: str) -> dict[str, Any]:
        return await self._transport.request("GET", f"/api/v1/applications/{application_id}/", platform=True)


class _Credentials:
    def __init__(self, transport: Any) -> None:
        self._transport = transport

    def list(self, **params: Any) -> dict[str, Any]:
        return self._transport.request("GET", "/api/v1/credentials/", params=params, platform=True)

    def create(self, *, application_id: str, **kwargs: Any) -> dict[str, Any]:
        """Create an application key; pass allowed_ips for an IPv4/IPv6 or CIDR allowlist."""
        body = {"application_id": application_id, **kwargs}
        return self._transport.request("POST", "/api/v1/credentials/", json=body, platform=True)

    def rotate(self, credential_id: str) -> dict[str, Any]:
        return self._transport.request("POST", f"/api/v1/credentials/{credential_id}/rotate/", platform=True)

    def delete(self, credential_id: str) -> dict[str, Any]:
        return self._transport.request("DELETE", f"/api/v1/credentials/{credential_id}/", platform=True)


class _AsyncCredentials:
    def __init__(self, transport: Any) -> None:
        self._transport = transport

    async def list(self, **params: Any) -> dict[str, Any]:
        return await self._transport.request("GET", "/api/v1/credentials/", params=params, platform=True)

    async def create(self, *, application_id: str, **kwargs: Any) -> dict[str, Any]:
        """Create an application key; pass allowed_ips for an IPv4/IPv6 or CIDR allowlist."""
        body = {"application_id": application_id, **kwargs}
        return await self._transport.request("POST", "/api/v1/credentials/", json=body, platform=True)

    async def rotate(self, credential_id: str) -> dict[str, Any]:
        return await self._transport.request("POST", f"/api/v1/credentials/{credential_id}/rotate/", platform=True)

    async def delete(self, credential_id: str) -> dict[str, Any]:
        return await self._transport.request("DELETE", f"/api/v1/credentials/{credential_id}/", platform=True)


_SCOPED_TOKEN_PATH = "/api/v1/platform-tokens/scoped/"


class _AccountTokens:
    def __init__(self, transport: Any) -> None:
        self._transport = transport

    def grantable_scopes(self) -> dict[str, Any]:
        return self._transport.request("GET", _SCOPED_TOKEN_PATH, platform=True)

    def create_scoped(self, *, scopes: list[str]) -> dict[str, Any]:
        """Issue a scoped personal token. Treat the response as a secret."""
        return self._transport.request("POST", _SCOPED_TOKEN_PATH, json={"scopes": scopes}, platform=True, retry=False)

    def me(self) -> dict[str, Any]:
        return self._transport.request("GET", "/api/v1/platform-tokens/me/", platform=True)


class _AsyncAccountTokens:
    def __init__(self, transport: Any) -> None:
        self._transport = transport

    async def grantable_scopes(self) -> dict[str, Any]:
        return await self._transport.request("GET", _SCOPED_TOKEN_PATH, platform=True)

    async def create_scoped(self, *, scopes: list[str]) -> dict[str, Any]:
        """Issue a scoped personal token. Treat the response as a secret."""
        return await self._transport.request(
            "POST", _SCOPED_TOKEN_PATH, json={"scopes": scopes}, platform=True, retry=False
        )

    async def me(self) -> dict[str, Any]:
        return await self._transport.request("GET", "/api/v1/platform-tokens/me/", platform=True)


class _Models:
    def __init__(self, transport: Any) -> None:
        self._transport = transport

    def list(self, **params: Any) -> dict[str, Any]:
        return self._transport.request("GET", "/api/v1/models/", params=params, platform=True)


class _AsyncModels:
    def __init__(self, transport: Any) -> None:
        self._transport = transport

    async def list(self, **params: Any) -> dict[str, Any]:
        return await self._transport.request("GET", "/api/v1/models/", params=params, platform=True)


class _Config:
    def __init__(self, transport: Any) -> None:
        self._transport = transport

    def get(self) -> dict[str, Any]:
        return self._transport.request("GET", "/api/v1/config/", platform=True)


class _AsyncConfig:
    def __init__(self, transport: Any) -> None:
        self._transport = transport

    async def get(self) -> dict[str, Any]:
        return await self._transport.request("GET", "/api/v1/config/", platform=True)


class _Documents:
    def __init__(self, transport: Any) -> None:
        self._transport = transport

    def navigation(self, **params: Any) -> dict[str, Any]:
        return self._transport.request(
            "GET", "/api/v1/documents/", params={**params, "view": "navigation"}, platform=True
        )


class _AsyncDocuments:
    def __init__(self, transport: Any) -> None:
        self._transport = transport

    async def navigation(self, **params: Any) -> dict[str, Any]:
        return await self._transport.request(
            "GET", "/api/v1/documents/", params={**params, "view": "navigation"}, platform=True
        )


class Platform:
    """Synchronous management-plane client."""

    def __init__(self, transport: Any) -> None:
        self.applications = _Applications(transport)
        self.credentials = _Credentials(transport)
        self.account_tokens = _AccountTokens(transport)
        self.models = _Models(transport)
        self.config = _Config(transport)
        self.documents = _Documents(transport)


class AsyncPlatform:
    """Async management-plane client."""

    def __init__(self, transport: Any) -> None:
        self.applications = _AsyncApplications(transport)
        self.credentials = _AsyncCredentials(transport)
        self.account_tokens = _AsyncAccountTokens(transport)
        self.models = _AsyncModels(transport)
        self.config = _AsyncConfig(transport)
        self.documents = _AsyncDocuments(transport)
