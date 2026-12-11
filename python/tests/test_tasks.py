from unittest.mock import AsyncMock, Mock

import pytest

from acedatacloud._runtime.tasks import AsyncTaskHandle, TaskHandle, task_status
from acedatacloud.resources.providers.nano_banana import AsyncNanoBanana, NanoBanana


@pytest.mark.asyncio
@pytest.mark.parametrize("asynchronous", [False, True])
async def test_nano_banana_layers_query_the_original_task_and_preserve_indices(asynchronous):
    completed = {
        "id": "layer-task",
        "finished_at": 1784362571.0,
        "response": {
            "success": True,
            "task_id": "layer-task",
            "data": [
                {"prompt": "Base", "image_url": "https://example.com/base.png", "z_index": 0},
                {"prompt": "Subject", "image_url": "https://example.com/subject.png", "z_index": 1},
                {"prompt": "Text", "image_url": "https://example.com/text.png", "z_index": 2},
            ],
        },
    }
    responses = [{"task_id": "layer-task"}, {"id": "layer-task", "response": None}, completed]
    transport = Mock(request=AsyncMock(side_effect=responses) if asynchronous else Mock(side_effect=responses))
    provider = AsyncNanoBanana(transport) if asynchronous else NanoBanana(transport)
    params = {
        "action": "edit",
        "model": "nano-banana-3",
        "prompt": "Separate the background, subject and text",
        "image_urls": ["https://example.com/poster.png"],
        "layers": True,
        "count": 1,
    }
    handle = await provider.generate(**params) if asynchronous else provider.generate(**params)
    assert not handle.done
    result = (
        await handle.wait(poll_interval=0, max_wait=1) if asynchronous else handle.wait(poll_interval=0, max_wait=1)
    )
    assert result == completed
    assert handle.done
    assert handle.urls() == [item["image_url"] for item in completed["response"]["data"]]
    assert transport.request.call_count == 3
    assert transport.request.call_args_list[0].args == ("POST", "/nano-banana/images")
    for query in transport.request.call_args_list[1:]:
        assert query.args == ("POST", "/nano-banana/tasks")
        assert query.kwargs["json"] == {"id": "layer-task", "action": "retrieve"}


@pytest.mark.parametrize(
    ("kind", "status", "prompt"),
    [
        ("regeneration", "succeeded", "An echoed input prompt"),
        ("h3_context_ir", "succeeded", "   "),
        ("h3_context_ir", "failed", "An intermediate prompt"),
    ],
)
def test_minimax_incomplete_prompt_is_not_success(kind, status, prompt):
    payload = {"response": {"task": {"task_type": kind, "status": status, "content": {"prompt": prompt}}}}
    assert task_status(payload) == "failed"


def test_wait_accepts_success_data_without_status():
    pending = {"response": {"success": True, "task_id": "task-1"}}
    completed = {
        "finished_at": 1784362571.0,
        "response": {
            "success": True,
            "task_id": "task-1",
            "data": [{"image_url": "https://cdn.example/image.png"}],
        },
    }
    transport = Mock()
    transport.request.side_effect = [pending, completed]
    handle = TaskHandle("task-1", "/nano-banana/tasks", transport)

    result = handle.wait(poll_interval=0, max_wait=1)

    assert result == completed
    assert transport.request.call_count == 2


def test_is_completed_accepts_explicit_status():
    transport = Mock()
    transport.request.return_value = {"response": {"status": "succeeded"}}

    assert TaskHandle("task-1", "/tasks", transport).is_completed() is True


@pytest.mark.parametrize(
    "state",
    [
        {"response": {"success": True, "data": []}},
        {"response": {"success": True, "data": None}},
        {"response": {"success": False, "error": "temporary"}},
        {"response": {"success": False, "error": None}},
        {"response": None},
        {"finished_at": 1784362571.0, "response": {"status": "processing", "success": True}},
    ],
)
def test_is_completed_waits_without_terminal_status_or_finished_at(state):
    transport = Mock()
    transport.request.return_value = state

    assert TaskHandle("task-1", "/tasks", transport).is_completed() is False


@pytest.mark.parametrize(
    ("state", "expected"),
    [
        ({"finished_at": 1784362571.0, "response": {"success": True, "data": None}}, True),
        ({"response": {"finished_at": 1784362571.0, "success": False}}, True),
        ({"finished_at": 1784362571.0, "response": {"success": None}}, False),
        ({"finished_at": 1784362571.0, "response": {"status": "succeeded", "success": False}}, True),
        ({"response": None, "status": "succeeded"}, True),
    ],
)
def test_is_completed_handles_statusless_terminal_shapes(state, expected):
    transport = Mock()
    transport.request.return_value = state

    assert TaskHandle("task-1", "/tasks", transport).is_completed() is expected


@pytest.mark.asyncio
async def test_async_wait_accepts_success_data_without_status():
    pending = {"response": {"success": True, "task_id": "task-1"}}
    completed = {
        "finished_at": 1784362571.0,
        "response": {
            "success": True,
            "data": [{"image_url": "https://cdn.example/image.png"}],
        },
    }
    transport = AsyncMock()
    transport.request.side_effect = [pending, completed]
    handle = AsyncTaskHandle("task-1", "/nano-banana/tasks", transport)

    result = await handle.wait(poll_interval=0, max_wait=1)

    assert result == completed
    assert transport.request.await_count == 2
