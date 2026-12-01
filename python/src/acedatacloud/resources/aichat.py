"""AI Chat resources — aichat/conversations endpoint."""

from __future__ import annotations

from typing import Any, Literal

AiChatModel = Literal[
    "gpt-6.2-astra",
    "gpt-6.2-sol",
    "gpt-6.1-sol",
    "mimo-v2.6-pro",
    "mimo-v2.6-flash",
    "gpt-6.1-terra",
    "gpt-6-sol",
    "gpt-6-luna",
    "grok-4.7",
    "gemini-3.8-flash",
    "gpt-6-astra",
    "gpt-5.6-luna",
    "gpt-5.6-terra",
    "gpt-5.6-sol-fast",
    "gpt-5.6-sol",
    "gpt-5.5",
    "gpt-5.5-pro",
    "gpt-5.4",
    "gpt-5.4-mini",
    "gpt-5.4-nano",
    "gpt-5.4-pro",
    "gpt-5.2",
    "gpt-5.1",
    "gpt-5.1-all",
    "gpt-5",
    "gpt-5-mini",
    "gpt-5-nano",
    "gpt-5-all",
    "gpt-4",
    "gpt-4-all",
    "gpt-4-turbo",
    "gpt-4-turbo-preview",
    "gpt-4-vision-preview",
    "gpt-4.1",
    "gpt-4.1-2025-04-14",
    "gpt-4.1-mini",
    "gpt-4.1-mini-2025-04-14",
    "gpt-4.1-nano",
    "gpt-4.1-nano-2025-04-14",
    "gpt-4.5-preview",
    "gpt-4.5-preview-2025-02-27",
    "gpt-4o",
    "gpt-4o-2024-05-13",
    "gpt-4o-2024-08-06",
    "gpt-4o-2024-11-20",
    "gpt-4o-all",
    "gpt-4o-image",
    "gpt-4o-mini",
    "gpt-4o-mini-2024-07-18",
    "gpt-4o-mini-search-preview",
    "gpt-4o-mini-search-preview-2025-03-11",
    "gpt-4o-search-preview",
    "gpt-4o-search-preview-2025-03-11",
    "o1",
    "o1-2024-12-17",
    "o1-all",
    "o1-mini",
    "o1-mini-2024-09-12",
    "o1-mini-all",
    "o1-preview",
    "o1-preview-2024-09-12",
    "o1-preview-all",
    "o1-pro",
    "o1-pro-2025-03-19",
    "o1-pro-all",
    "o3",
    "o3-2025-04-16",
    "o3-all",
    "o3-mini",
    "o3-mini-2025-01-31",
    "o3-mini-2025-01-31-high",
    "o3-mini-2025-01-31-low",
    "o3-mini-2025-01-31-medium",
    "o3-mini-all",
    "o3-mini-high",
    "o3-mini-high-all",
    "o3-mini-low",
    "o3-mini-medium",
    "o3-pro",
    "o3-pro-2025-06-10",
    "o4-mini",
    "o4-mini-2025-04-16",
    "o4-mini-all",
    "o4-mini-high-all",
    "deepseek-v4.1-flash-1017",
    "deepseek-v4.1-flash",
    "deepseek-v4-flash",
    "grok-4.5",
    "deepseek-flash",
    "deepseek-v4-pro",
    "deepseek-v3.2",
    "grok-3",
    "glm-5.3",
    "glm-5.2",
    "glm-5.1",
    "glm-5",
    "glm-5-turbo",
    "glm-4.7",
    "glm-4.6",
    "glm-4.5",
    "glm-4.5v",
    "glm-3-turbo",
]


class AiChat:
    """Synchronous AI chat client."""

    def __init__(self, transport: Any) -> None:
        self._transport = transport

    def create(
        self,
        *,
        model: str | None = None,
        question: str | None = None,
        action: Literal["chat", "retrieve", "retrieve_batch", "update", "delete"] | None = None,
        id: str | None = None,
        preset: str | None = None,
        stateful: bool | None = None,
        references: list[str] | None = None,
        ids: list[str] | None = None,
        title: str | None = None,
        messages: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        if action in (None, "chat"):
            if model is None or question is None:
                raise ValueError("Chat requires model and question")
        elif action in ("retrieve", "update", "delete"):
            if id is None:
                raise ValueError(f"{action} requires id")
        elif action == "retrieve_batch":
            if ids is None and "user_id" not in kwargs and "application_id" not in kwargs:
                raise ValueError("retrieve_batch requires ids, user_id or application_id")
        else:
            raise ValueError(f"Unsupported conversation action: {action}")
        body: dict[str, Any] = {**kwargs}
        if model is not None:
            body["model"] = model
        if question is not None:
            body["question"] = question
        if action is not None:
            body["action"] = action
        if ids is not None:
            body["ids"] = ids
        if title is not None:
            body["title"] = title
        if messages is not None:
            body["messages"] = messages
        if id is not None:
            body["id"] = id
        if preset is not None:
            body["preset"] = preset
        if stateful is not None:
            body["stateful"] = stateful
        if references is not None:
            body["references"] = references
        return self._transport.request("POST", "/aichat/conversations", json=body)


class AsyncAiChat:
    """Async AI chat client."""

    def __init__(self, transport: Any) -> None:
        self._transport = transport

    async def create(
        self,
        *,
        model: str | None = None,
        question: str | None = None,
        action: Literal["chat", "retrieve", "retrieve_batch", "update", "delete"] | None = None,
        id: str | None = None,
        preset: str | None = None,
        stateful: bool | None = None,
        references: list[str] | None = None,
        ids: list[str] | None = None,
        title: str | None = None,
        messages: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        if action in (None, "chat"):
            if model is None or question is None:
                raise ValueError("Chat requires model and question")
        elif action in ("retrieve", "update", "delete"):
            if id is None:
                raise ValueError(f"{action} requires id")
        elif action == "retrieve_batch":
            if ids is None and "user_id" not in kwargs and "application_id" not in kwargs:
                raise ValueError("retrieve_batch requires ids, user_id or application_id")
        else:
            raise ValueError(f"Unsupported conversation action: {action}")
        body: dict[str, Any] = {**kwargs}
        if model is not None:
            body["model"] = model
        if question is not None:
            body["question"] = question
        if action is not None:
            body["action"] = action
        if ids is not None:
            body["ids"] = ids
        if title is not None:
            body["title"] = title
        if messages is not None:
            body["messages"] = messages
        if id is not None:
            body["id"] = id
        if preset is not None:
            body["preset"] = preset
        if stateful is not None:
            body["stateful"] = stateful
        if references is not None:
            body["references"] = references
        return await self._transport.request("POST", "/aichat/conversations", json=body)
