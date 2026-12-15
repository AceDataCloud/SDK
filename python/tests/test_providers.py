"""The provider axis: one namespace per service, generated from the specs."""

from __future__ import annotations

import importlib.util
import inspect
import typing
from unittest.mock import AsyncMock, Mock

import pytest

from acedatacloud import AceDataCloud, AsyncAceDataCloud
from acedatacloud._runtime.tasks import AsyncTaskHandle, TaskHandle

# Every service the platform exposes as a non-private generation API.
GENERATED = (
    "acemusic",
    "flux",
    "seedream",
    "nano_banana",
    "seedance",
    "suno",
    "producer",
    "fish",
    "hailuo",
    "wan",
    "luma",
    "happyhorse",
    "maestro",
    "minimax",
    "dreamina",
    "localization",
)
HAND_WRITTEN = ("kling", "veo", "openai", "webextrator", "shorturl")


@pytest.fixture
def client():
    return AceDataCloud(api_token="test-token")


@pytest.mark.parametrize("client_type", [AceDataCloud, AsyncAceDataCloud])
def test_private_digitalhuman_not_exposed(client_type):
    from acedatacloud.resources import providers

    assert not hasattr(client_type(api_token="test-token"), "digitalhuman")
    assert not hasattr(providers, "Digitalhuman")
    assert not hasattr(providers, "AsyncDigitalhuman")
    assert importlib.util.find_spec("acedatacloud.resources.providers.digitalhuman") is None


@pytest.mark.parametrize("name", GENERATED + HAND_WRITTEN)
def test_provider_namespace_exists(client, name):
    assert hasattr(client, name), f"client.{name} is missing"


@pytest.mark.parametrize("name", GENERATED + HAND_WRITTEN)
def test_async_client_has_the_same_namespaces(name):
    assert hasattr(AsyncAceDataCloud(api_token="test-token"), name)


@pytest.mark.parametrize("name", GENERATED)
def test_sync_and_async_bind_different_classes(client, name):
    """A sync client holding an async provider would fail only at call time."""
    sync_class = type(getattr(client, name)).__name__
    async_class = type(getattr(AsyncAceDataCloud(api_token="t"), name)).__name__
    assert async_class == f"Async{sync_class}"


def test_generation_returns_a_task_handle(client):
    """Consistently a handle — never sometimes a dict, which is what the old
    modality methods did depending on the server's runtime response shape."""
    transport = Mock()
    transport.request.return_value = {"success": True, "task_id": "t-1"}
    client.flux._transport = transport

    result = client.flux.generate(action="generate", prompt="a cat", size="1024x1024")
    assert isinstance(result, TaskHandle)
    assert result.id == "t-1"


@pytest.mark.asyncio
async def test_async_generation_returns_an_async_handle():
    client = AsyncAceDataCloud(api_token="t")

    async def request(*_args, **_kwargs):
        return {"success": True, "task_id": "t-2"}

    client.flux._transport = Mock(request=request)
    assert isinstance(await client.flux.generate(action="generate", prompt="a cat", size="1024x1024"), AsyncTaskHandle)


def test_wan_video_edit_serializes_zero_duration_and_source_audio(client):
    transport = Mock()
    transport.request.return_value = {"task_id": "wan-job"}
    client.wan._transport = transport
    media = [{"type": "video", "url": "https://example.test/clip.mp4"}]

    job = client.wan.generate(model="wan2.7-videoedit", media=media, duration=0, audio_setting="origin")

    assert job.id == "wan-job"
    assert transport.request.call_args.args == ("POST", "/wan/videos")
    body = transport.request.call_args.kwargs["json"]
    assert body["model"] == "wan2.7-videoedit"
    assert body["duration"] == 0
    assert body["audio_setting"] == "origin"
    assert body["media"] == media
    assert body["async"] is True


@pytest.mark.parametrize("model", ["nano-banana-2.1", "nano-banana-3"])
@pytest.mark.parametrize("action", ["generate", "edit"])
@pytest.mark.parametrize("resolution", ["1K", "2K", "4K"])
@pytest.mark.parametrize("aspect_ratio", ["1:1", "auto", "21:9", "5:4", "4:5", "1:4", "4:1", "1:8", "8:1"])
def test_nano_banana_serializes_public_contract(client, model, action, resolution, aspect_ratio):
    transport = Mock()
    transport.request.return_value = {}
    client.nano_banana._transport = transport
    params = {
        "action": action,
        "model": model,
        "prompt": "A vase",
        "resolution": resolution,
        "aspect_ratio": aspect_ratio,
    }
    if action == "edit":
        params["image_urls"] = ["https://example.com/vase.png"]

    handle = client.nano_banana.generate(**params)

    assert isinstance(handle, TaskHandle)
    transport.request.assert_called_once_with("POST", "/nano-banana/images", json={**params, "count": 1, "async": True})


@pytest.mark.asyncio
@pytest.mark.parametrize("model", ["nano-banana-2.1", "nano-banana-3"])
@pytest.mark.parametrize("action", ["generate", "edit"])
@pytest.mark.parametrize("resolution", ["1K", "2K", "4K"])
@pytest.mark.parametrize("aspect_ratio", ["auto", "21:9", "5:4", "4:5", "1:4", "4:1", "1:8", "8:1"])
async def test_async_nano_banana_serializes_public_contract(model, action, resolution, aspect_ratio):
    from unittest.mock import AsyncMock

    async with AsyncAceDataCloud(api_token="test-token") as client:
        transport = Mock(request=AsyncMock(return_value={}))
        client.nano_banana._transport = transport
        params = {
            "action": action,
            "model": model,
            "prompt": "A vase",
            "resolution": resolution,
            "aspect_ratio": aspect_ratio,
        }
        if action == "edit":
            params["image_urls"] = ["https://example.com/vase.png"]

        handle = await client.nano_banana.generate(**params)

        assert isinstance(handle, AsyncTaskHandle)
        transport.request.assert_awaited_once_with(
            "POST", "/nano-banana/images", json={**params, "count": 1, "async": True}
        )


@pytest.mark.asyncio
@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("model", [None, "gpt-4o-mini"])
async def test_localization_current_model_default(asynchronous, model):
    transport = Mock(request=AsyncMock(return_value={}) if asynchronous else Mock(return_value={}))
    client = AsyncAceDataCloud(api_token="test-token") if asynchronous else AceDataCloud(api_token="test-token")
    client.localization._transport = transport
    params = {"input": {"title": "Hello"}, "locale": "en", "extension": "json"}
    if model is not None:
        params["model"] = model
    result = client.localization.translate(**params)
    if asynchronous:
        await result
        await client.close()
    else:
        client.close()
    transport.request.assert_called_once_with(
        "POST", "/localization/translate", json={**params, "model": "gpt-4o-mini"}
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    "model",
    ["nano-banana", "nano-banana-2-lite", "nano-banana-2", "nano-banana-2.1", "nano-banana-3", "nano-banana-pro"],
)
async def test_nano_banana_edits_leave_reference_frame_to_server(asynchronous, model):
    transport = Mock(request=AsyncMock(return_value={}) if asynchronous else Mock(return_value={}))
    client = AsyncAceDataCloud(api_token="test-token") if asynchronous else AceDataCloud(api_token="test-token")
    client.nano_banana._transport = transport
    params = {
        "action": "edit",
        "model": model,
        "prompt": "Sharpen the image",
        "image_urls": ["https://example.test/input.png"],
        "resolution": "1K",
    }
    result = client.nano_banana.generate(**params)
    if asynchronous:
        await result
        await client.close()
    else:
        client.close()
    transport.request.assert_called_once_with("POST", "/nano-banana/images", json={**params, "count": 1, "async": True})


def test_nano_banana_model_defaults_and_public_variants(client):
    from acedatacloud.resources.providers.nano_banana import NanoBananaAspectRatio, NanoBananaModel

    assert {"auto", "21:9", "5:4", "4:5", "1:4", "4:1", "1:8", "8:1"} <= set(typing.get_args(NanoBananaAspectRatio))
    models = typing.get_args(NanoBananaModel)
    assert "nano-banana-2.1" in models
    assert "nano-banana-3" in models
    assert "nano-banana-3:official" not in models
    assert "nano-banana-2.1:official" not in models
    assert "nano-banana-2:official" in models
    transport = Mock()
    transport.request.return_value = {}
    client.nano_banana._transport = transport

    client.nano_banana.generate(action="generate", prompt="A vase")

    assert "model" not in transport.request.call_args.kwargs["json"]
    assert "resolution" not in transport.request.call_args.kwargs["json"]
    assert "background" not in transport.request.call_args.kwargs["json"]
    assert "layers" not in transport.request.call_args.kwargs["json"]


@pytest.mark.asyncio
@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("action", ["generate", "edit"])
@pytest.mark.parametrize(
    "options",
    [
        {"resolution": "8K"},
        {"background": "auto", "layers": False},
        {"background": "opaque", "layers": False},
        {"background": "transparent", "layers": False},
        {"layers": True},
        {"background": "auto", "layers": True},
        {"background": "opaque", "layers": True},
    ],
)
async def test_nano_banana_3_background_layers_and_8k(asynchronous, action, options):
    transport = Mock(request=AsyncMock(return_value={}) if asynchronous else Mock(return_value={}))
    client_type = AsyncAceDataCloud if asynchronous else AceDataCloud
    client = client_type(api_token="test-token")
    client.nano_banana._transport = transport
    params = {"action": action, "model": "nano-banana-3", "prompt": "A vase", **options}
    if action == "edit":
        params["image_urls"] = ["https://example.com/vase.png"]
    hints = typing.get_type_hints(client.nano_banana.generate)
    assert "8K" in typing.get_args(typing.get_args(hints["resolution"])[0])
    assert set(typing.get_args(typing.get_args(hints["background"])[0])) == {"auto", "opaque", "transparent"}
    assert hints["layers"] == bool | None

    if asynchronous:
        await client.nano_banana.generate(**params)
        transport.request.assert_awaited_once_with(
            "POST", "/nano-banana/images", json={**params, "count": 1, "async": True}
        )
    else:
        client.nano_banana.generate(**params)
        transport.request.assert_called_once_with(
            "POST", "/nano-banana/images", json={**params, "count": 1, "async": True}
        )
    if asynchronous:
        await client.close()
    else:
        client.close()


@pytest.mark.asyncio
@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("action", ["generate", "remaster"])
@pytest.mark.parametrize("model", [None, "chirp-v6", "chirp-v6-wild", "chirp-v6-mini", "chirp-v5-5", "chirp-v3-0"])
async def test_suno_model_selection_preserves_omission_and_explicit_ids(asynchronous, action, model):
    transport = Mock(request=AsyncMock(return_value={}) if asynchronous else Mock(return_value={}))
    client_type = AsyncAceDataCloud if asynchronous else AceDataCloud
    client = client_type(api_token="test-token")
    client.suno._transport = transport
    options = {
        "action": action,
        **({"prompt": "A jazz song"} if action == "generate" else {"audio_id": "source-audio"}),
    }
    if model is not None:
        options["model"] = model

    if asynchronous:
        await client.suno.generate(**options)
        transport.request.assert_awaited_once_with("POST", "/suno/audios", json={**options, "async": True})
    else:
        client.suno.generate(**options)
        transport.request.assert_called_once_with("POST", "/suno/audios", json={**options, "async": True})


@pytest.mark.parametrize("mode", [None, "full_song", "candidates"])
def test_suno_replacement_serializes_local_lyrics(client, mode):
    transport = Mock()
    transport.request.return_value = {}
    client.suno._transport = transport
    options = {
        "action": "replace_section",
        "audio_id": "source-audio",
        "lyric": "Local new lyrics",
        "prompt": "Local new lyrics",
        "replace_section_start": 0.0,
        "replace_section_end": 12.5,
    }
    if mode is not None:
        options["replace_section_result_mode"] = mode

    handle = client.suno.generate(**options)

    assert isinstance(handle, TaskHandle)
    transport.request.assert_called_once_with("POST", "/suno/audios", json={**options, "async": True})
    assert "replace_section_result_mode" in inspect.signature(client.suno.generate).parameters


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", [None, "full_song", "candidates"])
async def test_async_suno_replacement_serializes_local_lyrics(mode):
    from unittest.mock import AsyncMock

    async with AsyncAceDataCloud(api_token="test-token") as client:
        transport = Mock(request=AsyncMock(return_value={}))
        client.suno._transport = transport
        options = {
            "action": "replace_section",
            "audio_id": "source-audio",
            "lyric": "Local new lyrics",
            "prompt": "Local new lyrics",
            "replace_section_start": 0.0,
            "replace_section_end": 12.5,
        }
        if mode is not None:
            options["replace_section_result_mode"] = mode

        handle = await client.suno.generate(**options)

        assert isinstance(handle, AsyncTaskHandle)
        transport.request.assert_awaited_once_with("POST", "/suno/audios", json={**options, "async": True})
        assert "replace_section_result_mode" in inspect.signature(client.suno.generate).parameters


@pytest.mark.parametrize("negative_tags", [None, "", "no distorted guitars; " * 100])
def test_suno_negative_tags_are_not_truncated(client, negative_tags):
    transport = Mock()
    transport.request.return_value = {}
    client.suno._transport = transport

    client.suno.generate(custom=True, negative_tags=negative_tags)

    expected = {"custom": True, "async": True}
    if negative_tags is not None:
        expected["negative_tags"] = negative_tags
    transport.request.assert_called_once_with("POST", "/suno/audios", json=expected)


@pytest.mark.asyncio
@pytest.mark.parametrize("negative_tags", [None, "", "no distorted guitars; " * 100])
async def test_async_suno_negative_tags_are_not_truncated(negative_tags):
    from unittest.mock import AsyncMock

    async with AsyncAceDataCloud(api_token="test-token") as client:
        transport = Mock(request=AsyncMock(return_value={}))
        client.suno._transport = transport

        await client.suno.generate(custom=True, negative_tags=negative_tags)

        expected = {"custom": True, "async": True}
        if negative_tags is not None:
            expected["negative_tags"] = negative_tags
        transport.request.assert_awaited_once_with("POST", "/suno/audios", json=expected)


@pytest.mark.parametrize(
    "options",
    [
        {"action": "generate", "prompt": "A jazz song"},
        {"action": "generate", "custom": True, "instrumental": True},
        {"action": "extend", "audio_id": "source-audio", "continue_at": 12.5, "lyric": "New verse"},
        {"action": "cover", "audio_id": "source-audio"},
    ],
)
def test_producer_does_not_require_lyric_and_prompt_for_every_action(client, options):
    transport = Mock()
    transport.request.return_value = {}
    client.producer._transport = transport
    client.producer.generate(**options)
    body = transport.request.call_args.kwargs["json"]
    for key, value in options.items():
        assert body[key] == value
    for key in ("lyric", "prompt"):
        if key not in options:
            assert key not in body
    assert transport.request.call_args.args == ("POST", "/producer/audios")


@pytest.mark.asyncio
async def test_async_producer_custom_instrumental_needs_no_lyric_or_prompt():
    from unittest.mock import AsyncMock

    async with AsyncAceDataCloud(api_token="test-token") as client:
        transport = Mock(request=AsyncMock(return_value={}))
        client.producer._transport = transport
        await client.producer.generate(action="generate", custom=True, instrumental=True)
        body = transport.request.call_args.kwargs["json"]
        assert body["custom"] is True
        assert body["instrumental"] is True
        assert "lyric" not in body
        assert "prompt" not in body


def test_required_flux_size_is_sent(client):
    transport = Mock()
    transport.request.return_value = {"task_id": "t-1"}
    client.flux._transport = transport

    client.flux.generate(action="generate", prompt="a cat", size="1024x1024")
    body = transport.request.call_args.kwargs["json"]
    assert body["size"] == "1024x1024"


def test_caller_value_beats_the_spec_default(client):
    transport = Mock()
    transport.request.return_value = {"task_id": "t-1"}
    client.flux._transport = transport

    client.flux.generate(action="generate", prompt="a cat", size="512x512")
    assert transport.request.call_args.kwargs["json"]["size"] == "512x512"


def test_seedance_25_serializes_public_contract(client):
    transport = Mock()
    transport.request.return_value = {"task_id": "seedance-25"}
    client.seedance._transport = transport

    client.seedance.generate(
        model="doubao-seedance-2-5-260628",
        content=[{"type": "text", "text": "Extend the scene"}],
        duration=30,
        camerafixed=True,
        omni_reference_task_type="extend",
        output_format="mov",
        tools=[{"type": "web_search"}],
    )

    body = transport.request.call_args.kwargs["json"]
    assert body["model"] == "doubao-seedance-2-5-260628"
    assert body["omni_reference_task_type"] == "extend"
    assert body["output_format"] == "mov"
    assert body["tools"] == [{"type": "web_search"}]
    assert body["camerafixed"] is True
    assert "camera_fixed" not in body


def test_seedance_20_does_not_receive_25_defaults(client):
    transport = Mock()
    transport.request.return_value = {"task_id": "seedance-20"}
    client.seedance._transport = transport
    client.seedance.generate(
        model="doubao-seedance-2-0-260128",
        content=[{"type": "text", "text": "A scene"}],
    )
    assert "output_format" not in transport.request.call_args.kwargs["json"]


@pytest.mark.asyncio
@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("generate_audio", [None, False, True])
@pytest.mark.parametrize("model", ["doubao-seedance-1-5-pro-251215", "doubao-seedance-2-0-260128"])
async def test_seedance_audio_preserves_server_default_and_explicit_choice(asynchronous, generate_audio, model):
    transport = Mock(request=AsyncMock(return_value={}) if asynchronous else Mock(return_value={}))
    client_type = AsyncAceDataCloud if asynchronous else AceDataCloud
    client = client_type(api_token="test-token")
    client.seedance._transport = transport
    options = {"model": model, "content": [{"type": "text", "text": "A scene"}]}
    if generate_audio is not None:
        options["generate_audio"] = generate_audio

    if asynchronous:
        await client.seedance.generate(**options)
    else:
        client.seedance.generate(**options)

    body = transport.request.call_args.kwargs["json"]
    assert "resolution" not in body
    if generate_audio is None:
        assert "generate_audio" not in body
    else:
        assert body["generate_audio"] is generate_audio


def test_seedream_omits_example_only_size(client):
    transport = Mock()
    transport.request.return_value = {
        "success": True,
        "task_id": "seedream-1",
        "data": [{"image_url": "https://cdn.example.com/seedream.png"}],
    }
    client.seedream._transport = transport

    handle = client.seedream.generate(model="doubao-seedream-5-0-260128", prompt="a cat")

    body = transport.request.call_args.kwargs["json"]
    assert "size" not in body
    assert handle.done
    assert handle.urls() == ["https://cdn.example.com/seedream.png"]


def test_seedream_sends_explicit_size(client):
    transport = Mock()
    transport.request.return_value = {"task_id": "seedream-1"}
    client.seedream._transport = transport

    client.seedream.generate(model="doubao-seedream-5-0-260128", prompt="a cat", size="4K")

    assert transport.request.call_args.kwargs["json"]["size"] == "4K"


def test_seedream_size_type_excludes_adaptive(client):
    hints = typing.get_type_hints(type(client.seedream).generate)
    size = hints["size"]
    literal = next((arg for arg in typing.get_args(size) if typing.get_origin(arg) is typing.Literal), None)
    assert literal is not None
    assert "adaptive" not in typing.get_args(literal)


def test_async_is_requested_by_default(client):
    """Otherwise a slow generation holds the HTTP connection open."""
    transport = Mock()
    transport.request.return_value = {"task_id": "t-1"}
    client.flux._transport = transport

    client.flux.generate(action="generate", prompt="a cat", size="1024x1024")
    assert transport.request.call_args.kwargs["json"]["async"] is True


def test_minimax_generate_builds_a_task_handle(client):
    transport = Mock()
    transport.request.return_value = {"task_id": "minimax-1"}
    client.minimax._transport = transport

    handle = client.minimax.generate(
        model="MiniMax-H3",
        content=[{"type": "text", "text": "A cat"}],
        resolution="2K",
        duration=5,
        ratio="16:9",
    )

    assert isinstance(handle, TaskHandle)
    assert handle.id == "minimax-1"
    assert transport.request.call_args.args == ("POST", "/minimax/videos")
    assert transport.request.call_args.kwargs["json"] == {
        "model": "MiniMax-H3",
        "content": [{"type": "text", "text": "A cat"}],
        "resolution": "2K",
        "duration": 5,
        "ratio": "16:9",
        "async": True,
    }


def test_minimax_synchronous_prompt_has_a_completed_handle(client):
    transport = Mock()
    task = {
        "id": "prompt-fixture",
        "task_type": "h3_context_ir",
        "status": "succeeded",
        "content": {"prompt": "Enhanced fixture prompt"},
    }
    transport.request.return_value = {"task": task}
    client.minimax._transport = transport
    content = [{"type": "text", "text": "A paper boat"}]

    handle = client.minimax.prompt_enhancement(
        model="MiniMax-H3", content=content, duration=5, ratio="16:9", async_=False
    )

    assert handle.id == "prompt-fixture"
    assert handle.done
    assert handle.urls() == []
    assert handle.wait() == {"response": {"task": task}}
    transport.request.assert_called_once_with(
        "POST",
        "/minimax/prompt-enhancement",
        json={"model": "MiniMax-H3", "content": content, "duration": 5, "ratio": "16:9", "async": False},
    )


@pytest.mark.asyncio
async def test_minimax_async_prompt_polls_for_text():
    transport = AsyncMock()
    completed = {
        "response": {
            "task": {
                "id": "prompt-fixture",
                "task_type": "h3_context_ir",
                "status": "succeeded",
                "content": {"prompt": "Enhanced fixture prompt"},
            }
        }
    }
    transport.request.side_effect = [{"task_id": "prompt-fixture"}, completed]
    async with AsyncAceDataCloud(api_token="fixture-token") as client:
        client.minimax._transport = transport
        handle = await client.minimax.prompt_enhancement(
            model="MiniMax-H3",
            content=[{"type": "text", "text": "A leaf"}],
            duration=5,
            ratio="1:1",
            callback_url="https://example.test/complete",
        )
        assert not handle.done
        assert await handle.wait(poll_interval=0, max_wait=1) == completed
        assert handle.done and handle.urls() == []
        transport.request.assert_any_await(
            "POST", "/minimax/tasks", json={"id": "prompt-fixture", "action": "retrieve"}
        )
        assert transport.request.await_args_list[0].kwargs["json"]["callback_url"] == "https://example.test/complete"


@pytest.mark.parametrize(
    "source",
    [
        {"source_task_id": "completed-768p"},
        {
            "content": [
                {"type": "text", "text": "A paper boat"},
                {"type": "video_url", "role": "base_video", "video_url": {"url": "https://example.test/base.mp4"}},
            ]
        },
    ],
)
def test_minimax_regenerate_polls_the_new_task(client, source):
    transport = Mock()
    completed = {
        "response": {
            "task": {
                "id": "new-2k",
                "task_type": "regeneration",
                "status": "succeeded",
                "content": {"url": "https://example.test/result.mp4"},
            }
        }
    }
    transport.request.side_effect = [{"task_id": "new-2k"}, completed]
    client.minimax._transport = transport
    handle = client.minimax.regenerate(model="MiniMax-H3", resolution="2K", **source)

    assert handle.id == "new-2k"
    assert handle.wait(poll_interval=0, max_wait=1) == completed
    assert handle.urls() == ["https://example.test/result.mp4"]
    transport.request.assert_any_call(
        "POST",
        "/minimax/regenerate",
        json={"model": "MiniMax-H3", "resolution": "2K", "aigc_watermark": False, "async": True, **source},
    )
    transport.request.assert_called_with("POST", "/minimax/tasks", json={"id": "new-2k", "action": "retrieve"})


def test_model_enum_is_typed(client):
    """A wrong model name should be a type error, not a runtime 400."""
    hints = typing.get_type_hints(type(client.flux).generate)
    model = hints["model"]
    args = typing.get_args(model)
    literal = next((a for a in args if typing.get_origin(a) is typing.Literal), None)
    assert literal is not None, "model should be a Literal of the spec's enum"
    assert "flux-dev" in typing.get_args(literal)


def test_extra_parameters_pass_through(client):
    """A parameter added upstream must be reachable before the SDK is regenerated."""
    transport = Mock()
    transport.request.return_value = {"task_id": "t-1"}
    client.flux._transport = transport

    client.flux.generate(action="generate", prompt="a cat", size="1024x1024", brand_new_flag=True)
    assert transport.request.call_args.kwargs["json"]["brand_new_flag"] is True


@pytest.mark.parametrize("name", GENERATED)
def test_every_provider_has_a_callable_method(client, name):
    provider = getattr(client, name)
    methods = [m for m, _ in inspect.getmembers(provider, inspect.ismethod) if not m.startswith("_")]
    assert methods, f"client.{name} exposes no methods"


def test_suno_keeps_its_secondary_endpoints(client):
    """A service with many endpoints must not collapse to just `generate`."""
    for method in ("generate", "lyrics", "wav", "mp4"):
        assert hasattr(client.suno, method), f"suno.{method} is missing"


def test_handle_is_born_complete_when_the_server_answered_synchronously(client):
    """Some endpoints return the artifact inline. `.wait()` must not then poll
    for a task that already finished — which is what made the documented
    `task.wait()` raise AttributeError before."""
    transport = Mock()
    transport.request.return_value = {
        "success": True,
        "task_id": "t-1",
        "data": [{"image_url": "https://cdn.example.com/a.png"}],
    }
    client.flux._transport = transport

    handle = client.flux.generate(action="generate", prompt="a cat", size="1024x1024")
    assert handle.done
    assert handle.wait() is not None
    assert handle.urls() == ["https://cdn.example.com/a.png"]
    assert transport.request.call_count == 1, "wait() must not poll a finished task"


def test_success_false_with_an_artifact_is_a_failure():
    """A finished-but-unsuccessful response must not be delivered as a success.

    `success: false` alone is ambiguous — some services use it for a retryable
    hiccup mid-run — but paired with an artifact the job has clearly ended.
    """
    from acedatacloud._runtime.tasks import task_status

    state = {"response": {"success": False, "video_url": "https://cdn.example.com/x.mp4"}}
    assert task_status(state) == "failed"


def test_success_false_without_an_artifact_keeps_waiting():
    from acedatacloud._runtime.tasks import task_status

    assert task_status({"response": {"success": False, "error": "temporary"}}) == ""


def test_get_records_a_terminal_state(client):
    """A caller driving its own poll loop only ever calls get().

    Without recording here, urls() and result() stay empty after a task has
    plainly finished — the failure looks like "generation succeeded but produced
    nothing", which is worse than an error.
    """
    from unittest.mock import Mock

    transport = Mock()
    transport.request.return_value = {"task_id": "t-1"}
    client.flux._transport = transport
    handle = client.flux.generate(action="generate", prompt="a cat", size="1024x1024")
    assert not handle.done

    transport.request.return_value = {
        "response": {
            "success": True,
            "finished_at": 1785145121.0,
            "data": [{"image_url": "https://cdn.example.com/a.png"}],
        }
    }
    handle.get()

    assert handle.done
    assert handle.urls() == ["https://cdn.example.com/a.png"]
    assert handle.result() is not None


def test_get_leaves_a_running_task_alone(client):
    from unittest.mock import Mock

    transport = Mock()
    transport.request.return_value = {"task_id": "t-1"}
    client.flux._transport = transport
    handle = client.flux.generate(action="generate", prompt="a cat", size="1024x1024")

    transport.request.return_value = {"response": {"status": "processing"}}
    handle.get()

    assert not handle.done
    assert handle.urls() == []


def test_a_structured_error_is_terminal_even_without_finished_at():
    """hailuo answers an unavailable-model request with success:false plus an
    error object and no finished_at. Reading that as "still running" makes the
    caller poll until timeout instead of showing the upstream's own reason."""
    from acedatacloud._runtime.tasks import task_status

    state = {
        "response": {
            "success": False,
            "error": {"code": "api_error", "message": "no channel available for minimax-t2v"},
            "task_id": "x",
        },
        "finished_at": None,
    }
    assert task_status(state) == "failed"


def test_a_transient_string_error_still_keeps_waiting():
    """Some services set success:false mid-run with a bare string and carry on.
    Only a structured error — a dict with a code — is the upstream's last word."""
    from acedatacloud._runtime.tasks import task_status

    assert task_status({"response": {"success": False, "error": "temporary"}}) == ""
    assert task_status({"response": {"success": False, "error": None}}) == ""


def test_seedream_pro_decomposition_omits_prompt_and_sends_layer_fields(client):
    transport = Mock()
    transport.request.return_value = {"task_id": "layer-task"}
    client.seedream._transport = transport

    client.seedream.generate(
        model="doubao-seedream-5-0-pro-260628",
        image="https://cdn.example.com/poster.png",
        size="1.5K",
        layer_decomposition=True,
    )

    body = transport.request.call_args.kwargs["json"]
    assert body["image"] == "https://cdn.example.com/poster.png"
    assert body["size"] == "1.5K"
    assert body["layer_decomposition"] is True
    assert "prompt" not in body


def test_fish_one_shot_reference_and_model_header(client):
    transport = Mock()
    transport.request.return_value = {"task_id": "fish-1"}
    client.fish._transport = transport

    client.fish.generate(
        text="New speech",
        model="s2.1-pro",
        references=[
            {
                "audio": "https://cdn.acedata.cloud/reference.mp3",
                "text": "Reference transcript",
            }
        ],
    )

    kwargs = transport.request.call_args.kwargs
    assert kwargs["extra_headers"] == {"model": "s2.1-pro"}
    assert kwargs["json"]["references"] == [
        {
            "audio": "https://cdn.acedata.cloud/reference.mp3",
            "text": "Reference transcript",
        }
    ]
    assert "model" not in kwargs["json"]
    assert "reference_id" not in kwargs["json"]


def test_flux_video_and_suno_mp3_keep_public_fields(client):
    transport = Mock()
    transport.request.return_value = {"task_id": "task-1"}
    client.flux._transport = transport
    handle = client.flux.videos(mode="t2v", prompt="ocean", generate_audio=False, draft=False, duration=5)
    assert isinstance(handle, TaskHandle)
    method, path = transport.request.call_args.args
    assert (method, path) == ("POST", "/flux/videos")
    body = transport.request.call_args.kwargs["json"]
    assert body["generate_audio"] is False and body["draft"] is False
    assert body["mode"] == "t2v"
    client.suno._transport = transport
    client.suno.mp3(audio_id="owned-audio")
    assert transport.request.call_args.args == ("POST", "/suno/mp3")
