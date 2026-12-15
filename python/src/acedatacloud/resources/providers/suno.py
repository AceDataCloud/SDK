"""Suno (suno) — generated from the platform OpenAPI spec.

Do not edit by hand: run ``python scripts/generate_providers.py``. Parameter
names, types, enums and required-ness all come from the live spec, so adding a
model upstream reaches the SDK without anyone retyping it.
"""

from __future__ import annotations

from typing import Any, Literal  # noqa: F401

from ..._runtime.tasks import AsyncTaskHandle, TaskHandle

SunoModel = Literal[
    "chirp-v6",
    "chirp-v6-wild",
    "chirp-v6-mini",
    "chirp-v6.1",
    "chirp-v6.1-wild",
    "chirp-v5-5",
    "chirp-v5",
    "chirp-v4-5-plus",
    "chirp-v4-5",
    "chirp-v4",
    "chirp-v3-5",
    "chirp-v3-0",
]
SunoAction = Literal[
    "generate",
    "extend",
    "upload_extend",
    "upload_cover",
    "concat",
    "cover",
    "artist_consistency",
    "artist_consistency_vox",
    "stems",
    "all_stems",
    "replace_section",
    "underpainting",
    "overpainting",
    "remaster",
    "mashup",
    "samples",
    "inspo",
]
SunoStatus = Literal[
    "queued",
    "uploading",
    "training",
    "ready",
    "failed",
    "archived",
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


class Suno:
    """Synchronous suno client."""

    def __init__(self, transport: Any) -> None:
        self._transport = transport

    def generate(
        self,
        *,
        lyric: str | None = None,
        model: SunoModel | None = None,
        style: str | None = None,
        title: str | None = None,
        action: SunoAction | None = None,
        custom: bool | None = None,
        prompt: str | None = None,
        audio_id: str | None = None,
        duration: int | None = None,
        weirdness: float | None = None,
        audio_urls: list[str] | None = None,
        persona_id: str | None = None,
        continue_at: float | None = None,
        samples_end: float | None = None,
        audio_weight: float | None = None,
        instrumental: bool | None = None,
        lyric_prompt: dict[str, Any] | None = None,
        vocal_gender: str | None = None,
        samples_start: float | None = None,
        negative_tags: str | None = None,
        style_influence: float | None = None,
        mashup_audio_ids: list[str] | None = None,
        overpainting_end: float | None = None,
        underpainting_end: float | None = None,
        overpainting_start: float | None = None,
        variation_category: str | None = None,
        replace_section_end: float | None = None,
        underpainting_start: float | None = None,
        replace_section_start: float | None = None,
        replace_section_result_mode: Literal["candidates", "full_song"] | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """Suno AI music generation API, generates 2 songs per request with extension support."""
        body: dict[str, Any] = {}
        if lyric is not None:
            body["lyric"] = lyric
        if model is not None:
            body["model"] = model
        if style is not None:
            body["style"] = style
        if title is not None:
            body["title"] = title
        if action is not None:
            body["action"] = action
        if custom is not None:
            body["custom"] = custom
        if prompt is not None:
            body["prompt"] = prompt
        if audio_id is not None:
            body["audio_id"] = audio_id
        if duration is not None:
            body["duration"] = duration
        if weirdness is not None:
            body["weirdness"] = weirdness
        if audio_urls is not None:
            body["audio_urls"] = audio_urls
        if persona_id is not None:
            body["persona_id"] = persona_id
        if continue_at is not None:
            body["continue_at"] = continue_at
        if samples_end is not None:
            body["samples_end"] = samples_end
        if audio_weight is not None:
            body["audio_weight"] = audio_weight
        if instrumental is not None:
            body["instrumental"] = instrumental
        if lyric_prompt is not None:
            body["lyric_prompt"] = lyric_prompt
        if vocal_gender is not None:
            body["vocal_gender"] = vocal_gender
        if samples_start is not None:
            body["samples_start"] = samples_start
        if negative_tags is not None:
            body["negative_tags"] = negative_tags
        if style_influence is not None:
            body["style_influence"] = style_influence
        if mashup_audio_ids is not None:
            body["mashup_audio_ids"] = mashup_audio_ids
        if overpainting_end is not None:
            body["overpainting_end"] = overpainting_end
        if underpainting_end is not None:
            body["underpainting_end"] = underpainting_end
        if overpainting_start is not None:
            body["overpainting_start"] = overpainting_start
        if variation_category is not None:
            body["variation_category"] = variation_category
        if replace_section_end is not None:
            body["replace_section_end"] = replace_section_end
        if underpainting_start is not None:
            body["underpainting_start"] = underpainting_start
        if replace_section_start is not None:
            body["replace_section_start"] = replace_section_start
        if replace_section_result_mode is not None:
            body["replace_section_result_mode"] = replace_section_result_mode
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        body["async"] = True if async_ is None else async_
        result = self._transport.request("POST", "/suno/audios", json=body)
        handle = TaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    def persona(
        self,
        *,
        name: str,
        audio_id: str,
        vocal_end: float | None = None,
        description: str | None = None,
        vocal_start: float | None = None,
        vox_audio_id: str | None = None,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno singer style API, set song style based on a generated song ID."""
        body: dict[str, Any] = {}
        body["name"] = name
        body["audio_id"] = audio_id
        if vocal_end is not None:
            body["vocal_end"] = vocal_end
        if description is not None:
            body["description"] = description
        if vocal_start is not None:
            body["vocal_start"] = vocal_start
        if vox_audio_id is not None:
            body["vox_audio_id"] = vox_audio_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return self._transport.request("POST", "/suno/persona", json=body)

    def mp4(
        self,
        *,
        audio_id: str,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno MP4 API, get MP4 file link via audio_id."""
        body: dict[str, Any] = {}
        body["audio_id"] = audio_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return self._transport.request("POST", "/suno/mp4", json=body)

    def voices(
        self,
        *,
        audio_url: str,
        name: str | None = None,
        description: str | None = None,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Voice Clone API. Create a custom voice persona from an uploaded audio file for voice cloning in music
        generation.
        """
        body: dict[str, Any] = {}
        body["audio_url"] = audio_url
        if name is not None:
            body["name"] = name
        if description is not None:
            body["description"] = description
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return self._transport.request("POST", "/suno/voices", json=body)

    def timing(
        self,
        *,
        audio_id: str,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno timeline API, get lyrics and audio timeline of generated music."""
        body: dict[str, Any] = {}
        body["audio_id"] = audio_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return self._transport.request("POST", "/suno/timing", json=body)

    def vox(
        self,
        *,
        audio_id: str,
        vocal_end: float | None = None,
        vocal_start: float | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """Suno vocal/instrumental stems API. Pass an audio_id to asynchronously produce vocal-only and
        instrumental-only stem files for remixing and creative reuse.
        """
        body: dict[str, Any] = {}
        body["audio_id"] = audio_id
        if vocal_end is not None:
            body["vocal_end"] = vocal_end
        if vocal_start is not None:
            body["vocal_start"] = vocal_start
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        body["async"] = True if async_ is None else async_
        result = self._transport.request("POST", "/suno/vox", json=body)
        handle = TaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    def wav(
        self,
        *,
        audio_id: str,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """SUNO allows generating higher quality wav files based on the existing audio_id."""
        body: dict[str, Any] = {}
        body["audio_id"] = audio_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        body["async"] = True if async_ is None else async_
        result = self._transport.request("POST", "/suno/wav", json=body)
        handle = TaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    def midi(
        self,
        *,
        audio_id: str,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """Suno MIDI API, retrieve MIDI data from generated music."""
        body: dict[str, Any] = {}
        body["audio_id"] = audio_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        body["async"] = True if async_ is None else async_
        result = self._transport.request("POST", "/suno/midi", json=body)
        handle = TaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    def style(
        self,
        *,
        prompt: str,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """SUNO allows us to input prompts to generate enhanced song styles."""
        body: dict[str, Any] = {}
        body["prompt"] = prompt
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return self._transport.request("POST", "/suno/style", json=body)

    def lyrics(
        self,
        *,
        model: SunoModel,
        prompt: dict[str, Any],
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno lyrics generation API. Generates structured song lyrics from a prompt; supports the default and
        remi-v1 models.
        """
        body: dict[str, Any] = {}
        body["model"] = model
        body["prompt"] = prompt
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return self._transport.request("POST", "/suno/lyrics", json=body)

    def mashup_lyrics(
        self,
        *,
        lyrics_a: str,
        lyrics_b: str,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno mashup lyrics API, merge two lyrics into a blended version."""
        body: dict[str, Any] = {}
        body["lyrics_a"] = lyrics_a
        body["lyrics_b"] = lyrics_b
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return self._transport.request("POST", "/suno/mashup-lyrics", json=body)

    def upload(
        self,
        *,
        audio_url: str,
        persona_id: str | None = None,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno reference audio upload API, upload audio to get an audio_id for extended generation."""
        body: dict[str, Any] = {}
        body["audio_url"] = audio_url
        if persona_id is not None:
            body["persona_id"] = persona_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return self._transport.request("POST", "/suno/upload", json=body)

    def mp3(
        self,
        *,
        audio_id: str,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """Suno Mp3"""
        body: dict[str, Any] = {}
        body["audio_id"] = audio_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        body["async"] = True if async_ is None else async_
        result = self._transport.request("POST", "/suno/mp3", json=body)
        handle = TaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    def availability(
        self,
        *,
        audio_id: str | None = None,
        persona_id: str | None = None,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Check Suno audio or persona availability."""
        body: dict[str, Any] = {}
        if audio_id is not None:
            body["audio_id"] = audio_id
        if persona_id is not None:
            body["persona_id"] = persona_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return self._transport.request("POST", "/suno/availability", json=body)

    def create_custom_model(
        self,
        *,
        name: str,
        audio_urls: list[str],
        idempotency_key: str | None = None,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta create operation on /suno/custom-models."""
        body: dict[str, Any] = {}
        body["name"] = name
        body["audio_urls"] = audio_urls
        body.update(extra)
        body["action"] = "create"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        return self._transport.request("POST", "/suno/custom-models", json=body, extra_headers=extra_headers)

    def generate_with_custom_model(
        self,
        *,
        id: str,
        lyric: str | None = None,
        lyric_prompt: str | None = None,
        style: str | None = None,
        negative_tags: str | None = None,
        title: str | None = None,
        instrumental: bool | None = None,
        vocal_gender: Literal["f", "m"] | None = None,
        weirdness: float | None = None,
        style_influence: float | None = None,
        duration: int | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """Suno Beta generate operation on /suno/custom-models."""
        body: dict[str, Any] = {}
        body["id"] = id
        if lyric is not None:
            body["lyric"] = lyric
        if lyric_prompt is not None:
            body["lyric_prompt"] = lyric_prompt
        if style is not None:
            body["style"] = style
        if negative_tags is not None:
            body["negative_tags"] = negative_tags
        if title is not None:
            body["title"] = title
        if instrumental is not None:
            body["instrumental"] = instrumental
        if vocal_gender is not None:
            body["vocal_gender"] = vocal_gender
        if weirdness is not None:
            body["weirdness"] = weirdness
        if style_influence is not None:
            body["style_influence"] = style_influence
        if duration is not None:
            body["duration"] = duration
        body.update(extra)
        body["action"] = "generate"
        if callback_url is not None:
            body["callback_url"] = callback_url
        if async_ is not None:
            body["async"] = async_
        result = self._transport.request("POST", "/suno/custom-models", json=body)
        handle = TaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    def get_custom_model(
        self,
        *,
        id: str,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta retrieve operation on /suno/custom-models."""
        body: dict[str, Any] = {}
        body["id"] = id
        body.update(extra)
        body["action"] = "retrieve"
        return self._transport.request("POST", "/suno/custom-models", json=body)

    def list_custom_models(
        self,
        *,
        limit: int | None = None,
        offset: int | None = None,
        status: SunoStatus | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta retrieve_batch operation on /suno/custom-models."""
        body: dict[str, Any] = {}
        if limit is not None:
            body["limit"] = limit
        if offset is not None:
            body["offset"] = offset
        if status is not None:
            body["status"] = status
        body.update(extra)
        body["action"] = "retrieve_batch"
        return self._transport.request("POST", "/suno/custom-models", json=body)

    def archive_custom_model(
        self,
        *,
        id: str,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta delete operation on /suno/custom-models."""
        body: dict[str, Any] = {}
        body["id"] = id
        body.update(extra)
        body["action"] = "delete"
        return self._transport.request("POST", "/suno/custom-models", json=body)

    def create_project(
        self,
        *,
        title: str,
        idempotency_key: str,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta create operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["title"] = title
        body.update(extra)
        body["action"] = "create"
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        return self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)

    def get_project(
        self,
        *,
        id: str,
        idempotency_key: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta retrieve operation on /suno/projects."""
        body: dict[str, Any] = {}
        body["id"] = id
        body.update(extra)
        body["action"] = "retrieve"
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        return self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)

    def save_project(
        self,
        *,
        id: str,
        state: dict[str, Any],
        idempotency_key: str,
        version_id: str | None = None,
        title: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta save operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["state"] = state
        if version_id is not None:
            body["version_id"] = version_id
        if title is not None:
            body["title"] = title
        body.update(extra)
        body["action"] = "save"
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        return self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)

    def upload_project_audio(
        self,
        *,
        id: str,
        version_id: str,
        audio_url: str,
        idempotency_key: str,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """Suno Beta upload operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["audio_url"] = audio_url
        body.update(extra)
        body["action"] = "upload"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        body["async"] = True if async_ is None else async_
        result = self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)
        handle = TaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    def add_project_track(
        self,
        *,
        id: str,
        version_id: str,
        audio_id: str,
        idempotency_key: str,
        name: str | None = None,
        start_beats: float | None = None,
        end_beats: float | None = None,
        gain: float | None = None,
        title: str | None = None,
        color: str | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """Suno Beta add_track operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["audio_id"] = audio_id
        if name is not None:
            body["name"] = name
        if start_beats is not None:
            body["start_beats"] = start_beats
        if end_beats is not None:
            body["end_beats"] = end_beats
        if gain is not None:
            body["gain"] = gain
        if title is not None:
            body["title"] = title
        if color is not None:
            body["color"] = color
        body.update(extra)
        body["action"] = "add_track"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        body["async"] = True if async_ is None else async_
        result = self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)
        handle = TaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    def generate_project_track(
        self,
        *,
        id: str,
        version_id: str,
        source_audio_id: str,
        model: SunoModel,
        start_seconds: float,
        end_seconds: float,
        render_audio_id: str,
        stem_control_tags: str,
        idempotency_key: str,
        title: str | None = None,
        tags: str | None = None,
        prompt: str | None = None,
        negative_tags: str | None = None,
        instrumental: bool | None = None,
        vocal_gender: Literal["f", "m", "unspecified"] | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """Suno Beta generate_track operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["source_audio_id"] = source_audio_id
        body["model"] = model
        body["start_seconds"] = start_seconds
        body["end_seconds"] = end_seconds
        body["render_audio_id"] = render_audio_id
        body["stem_control_tags"] = stem_control_tags
        if title is not None:
            body["title"] = title
        if tags is not None:
            body["tags"] = tags
        if prompt is not None:
            body["prompt"] = prompt
        if negative_tags is not None:
            body["negative_tags"] = negative_tags
        if instrumental is not None:
            body["instrumental"] = instrumental
        if vocal_gender is not None:
            body["vocal_gender"] = vocal_gender
        body.update(extra)
        body["action"] = "generate_track"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        body["async"] = True if async_ is None else async_
        result = self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)
        handle = TaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    def replace_project_section(
        self,
        *,
        id: str,
        version_id: str,
        source_audio_id: str,
        model: SunoModel,
        start_seconds: float,
        end_seconds: float,
        idempotency_key: str,
        title: str | None = None,
        tags: str | None = None,
        prompt: str | None = None,
        replacement_lyrics: str | None = None,
        fixed: bool | None = None,
        negative_tags: str | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """Suno Beta replace_section operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["source_audio_id"] = source_audio_id
        body["model"] = model
        body["start_seconds"] = start_seconds
        body["end_seconds"] = end_seconds
        if title is not None:
            body["title"] = title
        if tags is not None:
            body["tags"] = tags
        if prompt is not None:
            body["prompt"] = prompt
        if replacement_lyrics is not None:
            body["replacement_lyrics"] = replacement_lyrics
        if fixed is not None:
            body["fixed"] = fixed
        if negative_tags is not None:
            body["negative_tags"] = negative_tags
        body.update(extra)
        body["action"] = "replace_section"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        body["async"] = True if async_ is None else async_
        result = self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)
        handle = TaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    def commit_project_candidate(
        self,
        *,
        id: str,
        version_id: str,
        operation_id: str,
        candidate_id: str,
        track_id: str,
        idempotency_key: str,
        start_beats: float | None = None,
        end_beats: float | None = None,
        name: str | None = None,
        gain: float | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """Suno Beta commit_candidate operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["operation_id"] = operation_id
        body["candidate_id"] = candidate_id
        body["track_id"] = track_id
        if start_beats is not None:
            body["start_beats"] = start_beats
        if end_beats is not None:
            body["end_beats"] = end_beats
        if name is not None:
            body["name"] = name
        if gain is not None:
            body["gain"] = gain
        body.update(extra)
        body["action"] = "commit_candidate"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        body["async"] = True if async_ is None else async_
        result = self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)
        handle = TaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    def remove_project_track(
        self,
        *,
        id: str,
        version_id: str,
        track_id: str,
        idempotency_key: str,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta remove_track operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["track_id"] = track_id
        body.update(extra)
        body["action"] = "remove_track"
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        return self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)

    def render_project(
        self,
        *,
        id: str,
        version_id: str,
        title: str,
        idempotency_key: str,
        lyrics: str | None = None,
        tags: str | None = None,
        start_beats: float | None = None,
        end_beats: float | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> TaskHandle:
        """Suno Beta render operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["title"] = title
        if lyrics is not None:
            body["lyrics"] = lyrics
        if tags is not None:
            body["tags"] = tags
        if start_beats is not None:
            body["start_beats"] = start_beats
        if end_beats is not None:
            body["end_beats"] = end_beats
        body.update(extra)
        body["action"] = "render"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        body["async"] = True if async_ is None else async_
        result = self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)
        handle = TaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle


class AsyncSuno:
    """Asynchronous suno client."""

    def __init__(self, transport: Any) -> None:
        self._transport = transport

    async def generate(
        self,
        *,
        lyric: str | None = None,
        model: SunoModel | None = None,
        style: str | None = None,
        title: str | None = None,
        action: SunoAction | None = None,
        custom: bool | None = None,
        prompt: str | None = None,
        audio_id: str | None = None,
        duration: int | None = None,
        weirdness: float | None = None,
        audio_urls: list[str] | None = None,
        persona_id: str | None = None,
        continue_at: float | None = None,
        samples_end: float | None = None,
        audio_weight: float | None = None,
        instrumental: bool | None = None,
        lyric_prompt: dict[str, Any] | None = None,
        vocal_gender: str | None = None,
        samples_start: float | None = None,
        negative_tags: str | None = None,
        style_influence: float | None = None,
        mashup_audio_ids: list[str] | None = None,
        overpainting_end: float | None = None,
        underpainting_end: float | None = None,
        overpainting_start: float | None = None,
        variation_category: str | None = None,
        replace_section_end: float | None = None,
        underpainting_start: float | None = None,
        replace_section_start: float | None = None,
        replace_section_result_mode: Literal["candidates", "full_song"] | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """Suno AI music generation API, generates 2 songs per request with extension support."""
        body: dict[str, Any] = {}
        if lyric is not None:
            body["lyric"] = lyric
        if model is not None:
            body["model"] = model
        if style is not None:
            body["style"] = style
        if title is not None:
            body["title"] = title
        if action is not None:
            body["action"] = action
        if custom is not None:
            body["custom"] = custom
        if prompt is not None:
            body["prompt"] = prompt
        if audio_id is not None:
            body["audio_id"] = audio_id
        if duration is not None:
            body["duration"] = duration
        if weirdness is not None:
            body["weirdness"] = weirdness
        if audio_urls is not None:
            body["audio_urls"] = audio_urls
        if persona_id is not None:
            body["persona_id"] = persona_id
        if continue_at is not None:
            body["continue_at"] = continue_at
        if samples_end is not None:
            body["samples_end"] = samples_end
        if audio_weight is not None:
            body["audio_weight"] = audio_weight
        if instrumental is not None:
            body["instrumental"] = instrumental
        if lyric_prompt is not None:
            body["lyric_prompt"] = lyric_prompt
        if vocal_gender is not None:
            body["vocal_gender"] = vocal_gender
        if samples_start is not None:
            body["samples_start"] = samples_start
        if negative_tags is not None:
            body["negative_tags"] = negative_tags
        if style_influence is not None:
            body["style_influence"] = style_influence
        if mashup_audio_ids is not None:
            body["mashup_audio_ids"] = mashup_audio_ids
        if overpainting_end is not None:
            body["overpainting_end"] = overpainting_end
        if underpainting_end is not None:
            body["underpainting_end"] = underpainting_end
        if overpainting_start is not None:
            body["overpainting_start"] = overpainting_start
        if variation_category is not None:
            body["variation_category"] = variation_category
        if replace_section_end is not None:
            body["replace_section_end"] = replace_section_end
        if underpainting_start is not None:
            body["underpainting_start"] = underpainting_start
        if replace_section_start is not None:
            body["replace_section_start"] = replace_section_start
        if replace_section_result_mode is not None:
            body["replace_section_result_mode"] = replace_section_result_mode
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        body["async"] = True if async_ is None else async_
        result = await self._transport.request("POST", "/suno/audios", json=body)
        handle = AsyncTaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    async def persona(
        self,
        *,
        name: str,
        audio_id: str,
        vocal_end: float | None = None,
        description: str | None = None,
        vocal_start: float | None = None,
        vox_audio_id: str | None = None,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno singer style API, set song style based on a generated song ID."""
        body: dict[str, Any] = {}
        body["name"] = name
        body["audio_id"] = audio_id
        if vocal_end is not None:
            body["vocal_end"] = vocal_end
        if description is not None:
            body["description"] = description
        if vocal_start is not None:
            body["vocal_start"] = vocal_start
        if vox_audio_id is not None:
            body["vox_audio_id"] = vox_audio_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return await self._transport.request("POST", "/suno/persona", json=body)

    async def mp4(
        self,
        *,
        audio_id: str,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno MP4 API, get MP4 file link via audio_id."""
        body: dict[str, Any] = {}
        body["audio_id"] = audio_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return await self._transport.request("POST", "/suno/mp4", json=body)

    async def voices(
        self,
        *,
        audio_url: str,
        name: str | None = None,
        description: str | None = None,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Voice Clone API. Create a custom voice persona from an uploaded audio file for voice cloning in music
        generation.
        """
        body: dict[str, Any] = {}
        body["audio_url"] = audio_url
        if name is not None:
            body["name"] = name
        if description is not None:
            body["description"] = description
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return await self._transport.request("POST", "/suno/voices", json=body)

    async def timing(
        self,
        *,
        audio_id: str,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno timeline API, get lyrics and audio timeline of generated music."""
        body: dict[str, Any] = {}
        body["audio_id"] = audio_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return await self._transport.request("POST", "/suno/timing", json=body)

    async def vox(
        self,
        *,
        audio_id: str,
        vocal_end: float | None = None,
        vocal_start: float | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """Suno vocal/instrumental stems API. Pass an audio_id to asynchronously produce vocal-only and
        instrumental-only stem files for remixing and creative reuse.
        """
        body: dict[str, Any] = {}
        body["audio_id"] = audio_id
        if vocal_end is not None:
            body["vocal_end"] = vocal_end
        if vocal_start is not None:
            body["vocal_start"] = vocal_start
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        body["async"] = True if async_ is None else async_
        result = await self._transport.request("POST", "/suno/vox", json=body)
        handle = AsyncTaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    async def wav(
        self,
        *,
        audio_id: str,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """SUNO allows generating higher quality wav files based on the existing audio_id."""
        body: dict[str, Any] = {}
        body["audio_id"] = audio_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        body["async"] = True if async_ is None else async_
        result = await self._transport.request("POST", "/suno/wav", json=body)
        handle = AsyncTaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    async def midi(
        self,
        *,
        audio_id: str,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """Suno MIDI API, retrieve MIDI data from generated music."""
        body: dict[str, Any] = {}
        body["audio_id"] = audio_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        body["async"] = True if async_ is None else async_
        result = await self._transport.request("POST", "/suno/midi", json=body)
        handle = AsyncTaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    async def style(
        self,
        *,
        prompt: str,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """SUNO allows us to input prompts to generate enhanced song styles."""
        body: dict[str, Any] = {}
        body["prompt"] = prompt
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return await self._transport.request("POST", "/suno/style", json=body)

    async def lyrics(
        self,
        *,
        model: SunoModel,
        prompt: dict[str, Any],
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno lyrics generation API. Generates structured song lyrics from a prompt; supports the default and
        remi-v1 models.
        """
        body: dict[str, Any] = {}
        body["model"] = model
        body["prompt"] = prompt
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return await self._transport.request("POST", "/suno/lyrics", json=body)

    async def mashup_lyrics(
        self,
        *,
        lyrics_a: str,
        lyrics_b: str,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno mashup lyrics API, merge two lyrics into a blended version."""
        body: dict[str, Any] = {}
        body["lyrics_a"] = lyrics_a
        body["lyrics_b"] = lyrics_b
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return await self._transport.request("POST", "/suno/mashup-lyrics", json=body)

    async def upload(
        self,
        *,
        audio_url: str,
        persona_id: str | None = None,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno reference audio upload API, upload audio to get an audio_id for extended generation."""
        body: dict[str, Any] = {}
        body["audio_url"] = audio_url
        if persona_id is not None:
            body["persona_id"] = persona_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return await self._transport.request("POST", "/suno/upload", json=body)

    async def mp3(
        self,
        *,
        audio_id: str,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """Suno Mp3"""
        body: dict[str, Any] = {}
        body["audio_id"] = audio_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        body["async"] = True if async_ is None else async_
        result = await self._transport.request("POST", "/suno/mp3", json=body)
        handle = AsyncTaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    async def availability(
        self,
        *,
        audio_id: str | None = None,
        persona_id: str | None = None,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Check Suno audio or persona availability."""
        body: dict[str, Any] = {}
        if audio_id is not None:
            body["audio_id"] = audio_id
        if persona_id is not None:
            body["persona_id"] = persona_id
        body.update(extra)
        if callback_url is not None:
            body["callback_url"] = callback_url
        return await self._transport.request("POST", "/suno/availability", json=body)

    async def create_custom_model(
        self,
        *,
        name: str,
        audio_urls: list[str],
        idempotency_key: str | None = None,
        callback_url: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta create operation on /suno/custom-models."""
        body: dict[str, Any] = {}
        body["name"] = name
        body["audio_urls"] = audio_urls
        body.update(extra)
        body["action"] = "create"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        return await self._transport.request("POST", "/suno/custom-models", json=body, extra_headers=extra_headers)

    async def generate_with_custom_model(
        self,
        *,
        id: str,
        lyric: str | None = None,
        lyric_prompt: str | None = None,
        style: str | None = None,
        negative_tags: str | None = None,
        title: str | None = None,
        instrumental: bool | None = None,
        vocal_gender: Literal["f", "m"] | None = None,
        weirdness: float | None = None,
        style_influence: float | None = None,
        duration: int | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """Suno Beta generate operation on /suno/custom-models."""
        body: dict[str, Any] = {}
        body["id"] = id
        if lyric is not None:
            body["lyric"] = lyric
        if lyric_prompt is not None:
            body["lyric_prompt"] = lyric_prompt
        if style is not None:
            body["style"] = style
        if negative_tags is not None:
            body["negative_tags"] = negative_tags
        if title is not None:
            body["title"] = title
        if instrumental is not None:
            body["instrumental"] = instrumental
        if vocal_gender is not None:
            body["vocal_gender"] = vocal_gender
        if weirdness is not None:
            body["weirdness"] = weirdness
        if style_influence is not None:
            body["style_influence"] = style_influence
        if duration is not None:
            body["duration"] = duration
        body.update(extra)
        body["action"] = "generate"
        if callback_url is not None:
            body["callback_url"] = callback_url
        if async_ is not None:
            body["async"] = async_
        result = await self._transport.request("POST", "/suno/custom-models", json=body)
        handle = AsyncTaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    async def get_custom_model(
        self,
        *,
        id: str,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta retrieve operation on /suno/custom-models."""
        body: dict[str, Any] = {}
        body["id"] = id
        body.update(extra)
        body["action"] = "retrieve"
        return await self._transport.request("POST", "/suno/custom-models", json=body)

    async def list_custom_models(
        self,
        *,
        limit: int | None = None,
        offset: int | None = None,
        status: SunoStatus | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta retrieve_batch operation on /suno/custom-models."""
        body: dict[str, Any] = {}
        if limit is not None:
            body["limit"] = limit
        if offset is not None:
            body["offset"] = offset
        if status is not None:
            body["status"] = status
        body.update(extra)
        body["action"] = "retrieve_batch"
        return await self._transport.request("POST", "/suno/custom-models", json=body)

    async def archive_custom_model(
        self,
        *,
        id: str,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta delete operation on /suno/custom-models."""
        body: dict[str, Any] = {}
        body["id"] = id
        body.update(extra)
        body["action"] = "delete"
        return await self._transport.request("POST", "/suno/custom-models", json=body)

    async def create_project(
        self,
        *,
        title: str,
        idempotency_key: str,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta create operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["title"] = title
        body.update(extra)
        body["action"] = "create"
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        return await self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)

    async def get_project(
        self,
        *,
        id: str,
        idempotency_key: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta retrieve operation on /suno/projects."""
        body: dict[str, Any] = {}
        body["id"] = id
        body.update(extra)
        body["action"] = "retrieve"
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        return await self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)

    async def save_project(
        self,
        *,
        id: str,
        state: dict[str, Any],
        idempotency_key: str,
        version_id: str | None = None,
        title: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta save operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["state"] = state
        if version_id is not None:
            body["version_id"] = version_id
        if title is not None:
            body["title"] = title
        body.update(extra)
        body["action"] = "save"
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        return await self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)

    async def upload_project_audio(
        self,
        *,
        id: str,
        version_id: str,
        audio_url: str,
        idempotency_key: str,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """Suno Beta upload operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["audio_url"] = audio_url
        body.update(extra)
        body["action"] = "upload"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        body["async"] = True if async_ is None else async_
        result = await self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)
        handle = AsyncTaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    async def add_project_track(
        self,
        *,
        id: str,
        version_id: str,
        audio_id: str,
        idempotency_key: str,
        name: str | None = None,
        start_beats: float | None = None,
        end_beats: float | None = None,
        gain: float | None = None,
        title: str | None = None,
        color: str | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """Suno Beta add_track operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["audio_id"] = audio_id
        if name is not None:
            body["name"] = name
        if start_beats is not None:
            body["start_beats"] = start_beats
        if end_beats is not None:
            body["end_beats"] = end_beats
        if gain is not None:
            body["gain"] = gain
        if title is not None:
            body["title"] = title
        if color is not None:
            body["color"] = color
        body.update(extra)
        body["action"] = "add_track"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        body["async"] = True if async_ is None else async_
        result = await self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)
        handle = AsyncTaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    async def generate_project_track(
        self,
        *,
        id: str,
        version_id: str,
        source_audio_id: str,
        model: SunoModel,
        start_seconds: float,
        end_seconds: float,
        render_audio_id: str,
        stem_control_tags: str,
        idempotency_key: str,
        title: str | None = None,
        tags: str | None = None,
        prompt: str | None = None,
        negative_tags: str | None = None,
        instrumental: bool | None = None,
        vocal_gender: Literal["f", "m", "unspecified"] | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """Suno Beta generate_track operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["source_audio_id"] = source_audio_id
        body["model"] = model
        body["start_seconds"] = start_seconds
        body["end_seconds"] = end_seconds
        body["render_audio_id"] = render_audio_id
        body["stem_control_tags"] = stem_control_tags
        if title is not None:
            body["title"] = title
        if tags is not None:
            body["tags"] = tags
        if prompt is not None:
            body["prompt"] = prompt
        if negative_tags is not None:
            body["negative_tags"] = negative_tags
        if instrumental is not None:
            body["instrumental"] = instrumental
        if vocal_gender is not None:
            body["vocal_gender"] = vocal_gender
        body.update(extra)
        body["action"] = "generate_track"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        body["async"] = True if async_ is None else async_
        result = await self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)
        handle = AsyncTaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    async def replace_project_section(
        self,
        *,
        id: str,
        version_id: str,
        source_audio_id: str,
        model: SunoModel,
        start_seconds: float,
        end_seconds: float,
        idempotency_key: str,
        title: str | None = None,
        tags: str | None = None,
        prompt: str | None = None,
        replacement_lyrics: str | None = None,
        fixed: bool | None = None,
        negative_tags: str | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """Suno Beta replace_section operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["source_audio_id"] = source_audio_id
        body["model"] = model
        body["start_seconds"] = start_seconds
        body["end_seconds"] = end_seconds
        if title is not None:
            body["title"] = title
        if tags is not None:
            body["tags"] = tags
        if prompt is not None:
            body["prompt"] = prompt
        if replacement_lyrics is not None:
            body["replacement_lyrics"] = replacement_lyrics
        if fixed is not None:
            body["fixed"] = fixed
        if negative_tags is not None:
            body["negative_tags"] = negative_tags
        body.update(extra)
        body["action"] = "replace_section"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        body["async"] = True if async_ is None else async_
        result = await self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)
        handle = AsyncTaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    async def commit_project_candidate(
        self,
        *,
        id: str,
        version_id: str,
        operation_id: str,
        candidate_id: str,
        track_id: str,
        idempotency_key: str,
        start_beats: float | None = None,
        end_beats: float | None = None,
        name: str | None = None,
        gain: float | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """Suno Beta commit_candidate operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["operation_id"] = operation_id
        body["candidate_id"] = candidate_id
        body["track_id"] = track_id
        if start_beats is not None:
            body["start_beats"] = start_beats
        if end_beats is not None:
            body["end_beats"] = end_beats
        if name is not None:
            body["name"] = name
        if gain is not None:
            body["gain"] = gain
        body.update(extra)
        body["action"] = "commit_candidate"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        body["async"] = True if async_ is None else async_
        result = await self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)
        handle = AsyncTaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle

    async def remove_project_track(
        self,
        *,
        id: str,
        version_id: str,
        track_id: str,
        idempotency_key: str,
        **extra: Any,
    ) -> dict[str, Any]:
        """Suno Beta remove_track operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["track_id"] = track_id
        body.update(extra)
        body["action"] = "remove_track"
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        return await self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)

    async def render_project(
        self,
        *,
        id: str,
        version_id: str,
        title: str,
        idempotency_key: str,
        lyrics: str | None = None,
        tags: str | None = None,
        start_beats: float | None = None,
        end_beats: float | None = None,
        async_: bool | None = None,
        wait: bool = False,
        poll_interval: float = 3.0,
        max_wait: float = 600.0,
        callback_url: str | None = None,
        **extra: Any,
    ) -> AsyncTaskHandle:
        """Suno Beta render operation on /suno/projects."""
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("Idempotency-Key must be supplied for this operation")
        body: dict[str, Any] = {}
        body["id"] = id
        body["version_id"] = version_id
        body["title"] = title
        if lyrics is not None:
            body["lyrics"] = lyrics
        if tags is not None:
            body["tags"] = tags
        if start_beats is not None:
            body["start_beats"] = start_beats
        if end_beats is not None:
            body["end_beats"] = end_beats
        body.update(extra)
        body["action"] = "render"
        if callback_url is not None:
            body["callback_url"] = callback_url
        extra_headers = {k: v for k, v in {"Idempotency-Key": idempotency_key}.items() if v is not None}
        body["async"] = True if async_ is None else async_
        result = await self._transport.request("POST", "/suno/projects", json=body, extra_headers=extra_headers)
        handle = AsyncTaskHandle(_task_id(result), "/suno/tasks", self._transport, submitted=result)
        if wait:
            await handle.wait(poll_interval=poll_interval, max_wait=max_wait)
        return handle
