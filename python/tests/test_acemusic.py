"""ACE Music wire contract and no-duplicate-submit behavior."""

from unittest.mock import AsyncMock, Mock

import httpx
import pytest
import respx

from acedatacloud import AceDataCloud
from acedatacloud._runtime.errors import TimeoutError
from acedatacloud._runtime.tasks import AsyncTaskHandle, TaskHandle, task_status


def test_provider_generation_without_retired_header():
    client = AceDataCloud(api_token="token")
    transport = Mock()
    transport.request.return_value = {"task_id": "original"}
    client.acemusic._transport = transport
    task = client.acemusic.generate(prompt="folk")
    assert isinstance(task, TaskHandle) and task.id == "original"
    args = transport.request.call_args
    assert args.args == ("POST", "/acemusic/audios")
    assert "extra_headers" not in args.kwargs
    assert args.kwargs["json"] == {
        "action": "generate",
        "prompt": "folk",
        "async": True,
    }


def test_group_state_outranks_one_song_and_partial_is_terminal():
    pending = {
        "state": "processing",
        "response": {"data": [{"state": "succeeded", "audio_url": "https://cdn.acedata.cloud/one.mp3"}]},
    }
    assert task_status(pending) == ""
    pending["state"] = "partial_failed"
    assert task_status(pending) == "failed"
    pending["state"] = "succeeded"
    pending["response"]["data"].append({"state": "failed"})
    assert task_status(pending) == "succeeded"


@pytest.mark.asyncio
@pytest.mark.parametrize("submitted", [True, False])
async def test_submission_unknown_stops_waiting_without_calling_it_failed(submitted):
    receipt = {
        "task_id": "original",
        "trace_id": "trace",
        "status": "submission_unknown",
        "error": {"code": "submission_unknown", "message": "Check with support"},
    }
    lookup = {"id": "original", "state": "processing", "response": receipt}
    expected = {"response": receipt} if submitted else lookup
    assert task_status(expected) == "submission_unknown"
    transport = Mock()
    transport.request.return_value = lookup
    handle = TaskHandle("original", "/acemusic/tasks", transport, receipt if submitted else None)
    assert handle.wait(poll_interval=0, max_wait=0.1) == expected
    assert handle.done and transport.request.call_count == (0 if submitted else 1)
    transport = Mock(request=AsyncMock(return_value=lookup))
    async_handle = AsyncTaskHandle("original", "/acemusic/tasks", transport, receipt if submitted else None)
    assert await async_handle.wait(poll_interval=0, max_wait=0.1) == expected
    assert async_handle.done and transport.request.await_count == (0 if submitted else 1)


@respx.mock
def test_timeout_never_resubmits_generation():
    route = respx.post("https://api.acedata.cloud/acemusic/audios").mock(side_effect=httpx.ReadTimeout("lost response"))
    client = AceDataCloud(api_token="token", base_url="https://api.acedata.cloud", max_retries=2)
    with pytest.raises(TimeoutError):
        client.acemusic.generate(prompt="folk")
    assert route.call_count == 1


def test_typed_task_filters_do_not_mix_pagination_modes():
    client = AceDataCloud(api_token="token")
    transport = Mock()
    transport.request.return_value = {"items": [], "count": 0}
    client.acemusic._transport = transport
    client.acemusic.tasks(action="list", type="audios", limit=10, offset=20, created_at_min=100.0, created_at_max=200.0)
    assert transport.request.call_args.kwargs["json"] == {
        "action": "list",
        "type": "audios",
        "limit": 10,
        "offset": 20,
        "created_at_min": 100.0,
        "created_at_max": 200.0,
    }
    client.acemusic.tasks(action="list", page=2, page_size=5)
    assert transport.request.call_args.kwargs["json"] == {"action": "list", "page": 2, "page_size": 5}
    client.acemusic.tasks(action="retrieve", id="original")
    assert transport.request.call_args.kwargs["json"] == {"action": "retrieve", "id": "original"}


@pytest.mark.parametrize(
    "parameters,expected",
    [
        (
            {"action": "upload", "audio_url": "https://example.com/reference.mp3", "name": "Reference"},
            {"action": "upload", "audio_url": "https://example.com/reference.mp3", "name": "Reference", "async": True},
        ),
        (
            {"action": "cover", "audio_id": "track-a", "lyric": "Verse", "style": "Folk"},
            {"action": "cover", "audio_id": "track-a", "lyric": "Verse", "style": "Folk", "async": True},
        ),
        (
            {
                "action": "mashup",
                "mashup_audio_ids": ["track-a", "track-b", "track-c"],
                "style_influence": 47,
                "lyric": "Verse",
                "style": "Folk",
                "audio_influence": 80,
            },
            {
                "action": "mashup",
                "mashup_audio_ids": ["track-a", "track-b", "track-c"],
                "style_influence": 47,
                "lyric": "Verse",
                "style": "Folk",
                "audio_influence": 80,
                "async": True,
            },
        ),
    ],
)
def test_reference_actions_do_not_inject_inapplicable_defaults(parameters, expected):
    client = AceDataCloud(api_token="token")
    transport = Mock()
    transport.request.return_value = {"task_id": "original"}
    client.acemusic._transport = transport
    client.acemusic.generate(**parameters)
    assert transport.request.call_args.kwargs["json"] == expected


def test_explicit_generate_model_and_custom_values_remain_on_the_wire():
    client = AceDataCloud(api_token="token")
    transport = Mock()
    transport.request.return_value = {"task_id": "original"}
    client.acemusic._transport = transport
    client.acemusic.generate(model="acemusic-v1", custom=False, prompt="folk")
    body = transport.request.call_args.kwargs["json"]
    assert body["model"] == "acemusic-v1" and body["custom"] is False


def test_asset_helpers_keep_free_reads_separate_from_paid_tasks():
    client = AceDataCloud(api_token="token")
    transport = Mock()
    client.acemusic._transport = transport
    transport.request.return_value = {"task_id": "job"}
    handle = client.acemusic.upload_asset(type="midi", url="https://example.com/song.mid")
    assert handle.id == "job"
    transport.request.assert_called_with(
        "POST",
        "/acemusic/assets",
        json={"action": "upload", "type": "midi", "url": "https://example.com/song.mid", "async": True},
    )
    transport.request.return_value = {"data": {"id": "asset", "type": "midi"}}
    assert client.acemusic.get_asset(id="asset")["data"]["id"] == "asset"
    transport.request.assert_called_with("POST", "/acemusic/assets", json={"action": "retrieve", "id": "asset"})
    transport.request.return_value = {"items": [], "count": 0}
    assert client.acemusic.list_assets(type="image", page=2, page_size=10) == {"items": [], "count": 0}
    transport.request.assert_called_with(
        "POST", "/acemusic/assets", json={"action": "retrieve", "type": "image", "page": 2, "page_size": 10}
    )
    transport.request.return_value = {"task_id": "song"}
    client.acemusic.generate(prompt="theme", asset_id="asset", asset_type="midi")
    assert transport.request.call_args.kwargs["json"] == {
        "action": "generate",
        "async": True,
        "prompt": "theme",
        "asset_id": "asset",
        "asset_type": "midi",
    }


@respx.mock
def test_timeout_never_resubmits_asset_upload():
    route = respx.post("https://api.acedata.cloud/acemusic/assets").mock(side_effect=httpx.ReadTimeout("lost"))
    client = AceDataCloud(api_token="token", base_url="https://api.acedata.cloud", max_retries=2)
    with pytest.raises(TimeoutError):
        client.acemusic.upload_asset(type="midi", url="https://example.com/song.mid")
    assert route.call_count == 1
