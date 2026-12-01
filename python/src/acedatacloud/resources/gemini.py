"""Gemini native GenerateContent JSON and SSE."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Iterator
from typing import Any
from urllib.parse import quote

from acedatacloud._runtime.transport import AsyncTransport, SyncTransport


def _model_path(model: str) -> str:
    return f"/v1/models/{quote(model, safe='')}"


class Gemini:
    def __init__(self, transport: SyncTransport) -> None:
        self._transport = transport

    def generate_content(self, *, model: str, contents: list[dict[str, Any]], **fields: Any) -> dict[str, Any]:
        """Send Gemini contents and optional native JSON fields such as generationConfig."""
        return self._transport.request(
            "POST", f"{_model_path(model)}:generateContent", json={"contents": contents, **fields}
        )

    def stream_generate_content(
        self, *, model: str, contents: list[dict[str, Any]], **fields: Any
    ) -> Iterator[dict[str, Any]]:
        """Yield the native JSON response objects from the Gemini SSE stream."""
        for chunk in self._transport.request_stream(
            "POST", f"{_model_path(model)}:streamGenerateContent?alt=sse", json={"contents": contents, **fields}
        ):
            yield json.loads(chunk)


class AsyncGemini:
    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def generate_content(self, *, model: str, contents: list[dict[str, Any]], **fields: Any) -> dict[str, Any]:
        """Send Gemini contents and optional native JSON fields such as generationConfig."""
        return await self._transport.request(
            "POST", f"{_model_path(model)}:generateContent", json={"contents": contents, **fields}
        )

    async def stream_generate_content(
        self, *, model: str, contents: list[dict[str, Any]], **fields: Any
    ) -> AsyncIterator[dict[str, Any]]:
        """Yield the native JSON response objects from the Gemini SSE stream."""
        async for chunk in self._transport.request_stream(
            "POST", f"{_model_path(model)}:streamGenerateContent?alt=sse", json={"contents": contents, **fields}
        ):
            yield json.loads(chunk)
