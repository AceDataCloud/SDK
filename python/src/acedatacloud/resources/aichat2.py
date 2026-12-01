"""Alpha AI Chat conversations on the /aichat2/conversations endpoint."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Iterator
from typing import Any, Literal, TypedDict

from acedatacloud._runtime.transport import AsyncTransport, SyncTransport

_PATH = "/aichat2/conversations"


class AiChatV2MessagePart(TypedDict, total=False):
    type: Literal["text", "image_url", "file_url"]
    text: str
    image_url: dict[str, str]
    file_url: dict[str, str]


class AiChatV2ToolResult(TypedDict, total=False):
    tool_use_id: str
    output: str
    is_error: bool


class AiChatV2Request(TypedDict, total=False):
    action: Literal["chat", "retrieve", "retrieve_batch", "update", "delete", "share", "unshare"]
    id: str
    model: str
    question: str
    message: str | list[AiChatV2MessagePart]
    stateful: bool
    references: list[str]
    preset: str
    max_turns: int
    async_: bool
    callback_url: str
    allowed_skills: list[str]
    allowed_mcp_servers: list[str]
    unattended_policy: dict[str, Any]
    tool_results: list[AiChatV2ToolResult]
    messages: list[dict[str, Any]]
    title: str
    user_id: str
    application_id: str
    model_group: Literal["chatgpt", "claude", "gemini", "grok", "kimi", "glm", "deepseek", "mimo"]
    offset: int
    limit: int


def _body(options: AiChatV2Request) -> dict[str, Any]:
    body = dict(options)
    if "async_" in body:
        body["async"] = body.pop("async_")
    return body


class AiChatV2:
    def __init__(self, transport: SyncTransport) -> None:
        self._transport = transport

    def create(self, options: AiChatV2Request) -> dict[str, Any]:
        """Send a JSON conversation action. Use retrieve with the returned ID after async chat."""
        return self._transport.request("POST", _PATH, json=_body(options))

    def create_stream(self, options: AiChatV2Request) -> Iterator[dict[str, Any]]:
        """Yield the structured events from an SSE conversation."""
        for chunk in self._transport.request_stream("POST", _PATH, json=_body(options)):
            yield json.loads(chunk)


class AsyncAiChatV2:
    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def create(self, options: AiChatV2Request) -> dict[str, Any]:
        """Send a JSON conversation action. Use retrieve with the returned ID after async chat."""
        return await self._transport.request("POST", _PATH, json=_body(options))

    async def create_stream(self, options: AiChatV2Request) -> AsyncIterator[dict[str, Any]]:
        """Yield the structured events from an SSE conversation."""
        async for chunk in self._transport.request_stream("POST", _PATH, json=_body(options)):
            yield json.loads(chunk)
