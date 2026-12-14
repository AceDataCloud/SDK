"""Magi (magi) — generated from the platform OpenAPI spec.

Do not edit by hand: run ``python scripts/generate_providers.py``. Parameter
names, types, enums and required-ness all come from the live spec, so adding a
model upstream reaches the SDK without anyone retyping it.
"""

from __future__ import annotations

from typing import Any, Literal  # noqa: F401

from ..._runtime.tasks import AsyncTaskHandle, TaskHandle

MagiRatio = Literal[
    "21:9",
    "16:9",
    "4:3",
    "1:1",
    "3:4",
    "9:16",
    "adaptive",
]


def _task_id(result: Any) -> str:
    """Task ids appear at the top level or nested under `data`."""
    if not isinstance(result, dict):
        return ""
    if result.get("task_id"):
        return str(result["task_id"])
    data = result.get("data")
    if isinstance(data, dict) and data.get("task_id"):
        return str(data["task_id"])
    return str(result.get("id") or "")


class Magi:
    """Synchronous magi client."""

    def __init__(self, transport: Any) -> None:
        self._transport = transport

    def generate(
        self,
        *,
        model: Literal["magi-2"] | None = None,
        prompt: str | None = None,
        first_frame_url: str | None = None,
        last_frame_url: str | None = None,
        image_urls: list[str] | None = None,
        video_urls: list[str] | None = None,
        audio_urls: list[str] | None = None,
        duration: int | None = None,
        ratio: MagiRatio | None = None,
        resolution: Literal["1080p"] | None = None,
        generate_audio: bool | None = None,
        enhance_prompt: bool | None = None,
        seed: int | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """Generate a MAGI video"""
        body: dict[str, Any] = {}
        body["model"] = model if model is not None else "magi-2"
        if prompt is not None:
            body["prompt"] = prompt
        if first_frame_url is not None:
            body["first_frame_url"] = first_frame_url
        if last_frame_url is not None:
            body["last_frame_url"] = last_frame_url
        if image_urls is not None:
            body["image_urls"] = image_urls
        if video_urls is not None:
            body["video_urls"] = video_urls
        if audio_urls is not None:
            body["audio_urls"] = audio_urls
        body["duration"] = duration if duration is not None else 5
        body["ratio"] = ratio if ratio is not None else "16:9"
        body["resolution"] = resolution if resolution is not None else "1080p"
        body["generate_audio"] = generate_audio if generate_audio is not None else True
        if enhance_prompt is not None:
            body["enhance_prompt"] = enhance_prompt
        if seed is not None:
            body["seed"] = seed
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        body["async"] = True if async_ is None else async_
        result = self._transport.request("POST", "/magi/videos", json=body)
        handle = TaskHandle(_task_id(result), "/magi/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    def tasks(
        self,
        *,
        action: Literal["retrieve", "retrieve_batch"] | None = None,
        id: str | None = None,
        trace_id: str | None = None,
        ids: list[str] | None = None,
        trace_ids: list[str] | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Retrieve a MAGI video task"""
        body: dict[str, Any] = {}
        body["action"] = action if action is not None else "retrieve"
        if id is not None:
            body["id"] = id
        if trace_id is not None:
            body["trace_id"] = trace_id
        if ids is not None:
            body["ids"] = ids
        if trace_ids is not None:
            body["trace_ids"] = trace_ids
        body.update(extra)
        return self._transport.request("POST", "/magi/tasks", json=body)


class AsyncMagi:
    """Asynchronous magi client."""

    def __init__(self, transport: Any) -> None:
        self._transport = transport

    async def generate(
        self,
        *,
        model: Literal["magi-2"] | None = None,
        prompt: str | None = None,
        first_frame_url: str | None = None,
        last_frame_url: str | None = None,
        image_urls: list[str] | None = None,
        video_urls: list[str] | None = None,
        audio_urls: list[str] | None = None,
        duration: int | None = None,
        ratio: MagiRatio | None = None,
        resolution: Literal["1080p"] | None = None,
        generate_audio: bool | None = None,
        enhance_prompt: bool | None = None,
        seed: int | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """Generate a MAGI video"""
        body: dict[str, Any] = {}
        body["model"] = model if model is not None else "magi-2"
        if prompt is not None:
            body["prompt"] = prompt
        if first_frame_url is not None:
            body["first_frame_url"] = first_frame_url
        if last_frame_url is not None:
            body["last_frame_url"] = last_frame_url
        if image_urls is not None:
            body["image_urls"] = image_urls
        if video_urls is not None:
            body["video_urls"] = video_urls
        if audio_urls is not None:
            body["audio_urls"] = audio_urls
        body["duration"] = duration if duration is not None else 5
        body["ratio"] = ratio if ratio is not None else "16:9"
        body["resolution"] = resolution if resolution is not None else "1080p"
        body["generate_audio"] = generate_audio if generate_audio is not None else True
        if enhance_prompt is not None:
            body["enhance_prompt"] = enhance_prompt
        if seed is not None:
            body["seed"] = seed
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        body["async"] = True if async_ is None else async_
        result = await self._transport.request("POST", "/magi/videos", json=body)
        handle = AsyncTaskHandle(_task_id(result), "/magi/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    async def tasks(
        self,
        *,
        action: Literal["retrieve", "retrieve_batch"] | None = None,
        id: str | None = None,
        trace_id: str | None = None,
        ids: list[str] | None = None,
        trace_ids: list[str] | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Retrieve a MAGI video task"""
        body: dict[str, Any] = {}
        body["action"] = action if action is not None else "retrieve"
        if id is not None:
            body["id"] = id
        if trace_id is not None:
            body["trace_id"] = trace_id
        if ids is not None:
            body["ids"] = ids
        if trace_ids is not None:
            body["trace_ids"] = trace_ids
        body.update(extra)
        return await self._transport.request("POST", "/magi/tasks", json=body)
