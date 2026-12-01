import json
from contextlib import AsyncExitStack
from inspect import isawaitable

import httpx
import pytest
import respx

from acedatacloud import AceDataCloud, APIError, AsyncAceDataCloud, ValidationError
from acedatacloud._runtime.tasks import AsyncTaskHandle, TaskHandle

BASE = "https://example.test"
MODELS = "/suno/custom-models"
PROJECTS = "/suno/projects"
CLIPS = [f"{BASE}/clip-{index}.mp3" for index in range(6)]
PROJECT = {"id": "project-fixture", "version_id": "revision-fixture"}
SAVED = {"id": PROJECT["id"], "version_id": "saved-revision"}
MODEL = {"id": "model-fixture"}
SEGMENT = {**PROJECT, "source_audio_id": "source-fixture", "model": "chirp-v6", "start_seconds": 0, "end_seconds": 5}

CASES = [
    (
        "create_custom_model",
        MODELS,
        "create",
        {"name": "Fixture", "audio_urls": CLIPS},
        {"success": True, **MODEL, "task_id": "training-fixture", "status": "queued"},
        None,
    ),
    (
        "generate_with_custom_model",
        MODELS,
        "generate",
        {**MODEL, "instrumental": False, "lyric": "Fixture verse", "async": True},
        {"success": True, "data": [{"id": "audio-fixture"}]},
        "song-task",
    ),
    ("get_custom_model", MODELS, "retrieve", MODEL, {"success": True, "data": MODEL}, None),
    (
        "list_custom_models",
        MODELS,
        "retrieve_batch",
        {"offset": 0},
        {"success": True, "data": {"items": [MODEL], "count": 1}},
        None,
    ),
    (
        "archive_custom_model",
        MODELS,
        "delete",
        MODEL,
        {"success": True, "data": {**MODEL, "status": "archived", "capacity_released": False}},
        None,
    ),
    ("create_project", PROJECTS, "create", {"title": "Fixture"}, {"success": True, "data": PROJECT}, None),
    ("get_project", PROJECTS, "retrieve", {"id": PROJECT["id"]}, {"success": True, "data": PROJECT}, None),
    (
        "save_project",
        PROJECTS,
        "save",
        {**PROJECT, "state": {"tracks": [], "timing": {"bps": 2}}},
        {"success": True, "task_id": "save-receipt", "data": SAVED},
        None,
    ),
    (
        "upload_project_audio",
        PROJECTS,
        "upload",
        {**PROJECT, "audio_url": f"{BASE}/source.mp3"},
        {"success": True, "data": {"id": PROJECT["id"], "candidate": {"id": "uploaded-fixture"}}},
        "upload-task",
    ),
    (
        "add_project_track",
        PROJECTS,
        "add_track",
        {**PROJECT, "audio_id": "audio-fixture", "gain": 0, "async": False},
        {"success": True, "data": SAVED},
        "add-task",
    ),
    (
        "generate_project_track",
        PROJECTS,
        "generate_track",
        {**SEGMENT, "render_audio_id": "render-fixture", "stem_control_tags": "drums", "instrumental": False},
        {"success": True, "data": {**PROJECT, "candidates": [{"id": "generated-fixture"}]}},
        "generation-task",
    ),
    (
        "replace_project_section",
        PROJECTS,
        "replace_section",
        {**SEGMENT, "fixed": False},
        {"success": True, "data": {**PROJECT, "candidates": [{"id": "replacement-fixture"}]}},
        "replacement-task",
    ),
    (
        "commit_project_candidate",
        PROJECTS,
        "commit_candidate",
        {
            **PROJECT,
            "operation_id": "origin-operation",
            "candidate_id": "candidate-fixture",
            "track_id": "track-fixture",
        },
        {"success": True, "data": SAVED},
        "commit-task",
    ),
    (
        "remove_project_track",
        PROJECTS,
        "remove_track",
        {**PROJECT, "track_id": "track-fixture"},
        {"success": True, "task_id": "remove-receipt", "data": {**SAVED, "removed_track_id": "track-fixture"}},
        None,
    ),
    (
        "render_project",
        PROJECTS,
        "render",
        {**PROJECT, "title": "Fixture", "start_beats": 0},
        {"success": True, "data": {"id": PROJECT["id"], "audio_url": f"{BASE}/render.mp3"}},
        "render-task",
    ),
]


@pytest.mark.asyncio
@pytest.mark.parametrize("asynchronous", [False, True], ids=["sync", "async"])
@pytest.mark.parametrize(
    "method,path,action,fields,result,task_id",
    [pytest.param(*case, id=case[0]) for case in CASES],
)
async def test_suno_beta_contract(asynchronous, method, path, action, fields, result, task_id) -> None:
    project_write = path == PROJECTS and action != "retrieve"
    key = f"caller-{action}" if project_write or method == "create_custom_model" else None
    error_key = f"conflicting-{action}" if project_write else key
    status, code = (409, "idempotency_key_conflict") if project_write else (400, "bad_request")
    error_type = APIError if project_write else ValidationError
    wire_body = {"action": action, **fields}
    if task_id and path == PROJECTS:
        wire_body.setdefault("async", True)

    options = dict(fields)
    if "async" in options:
        options["async_"] = options.pop("async")
    if key is not None:
        options["idempotency_key"] = key
    accepted = {"task_id": task_id, "trace_id": "acceptance-trace"} if task_id else result

    with respx.mock() as router:
        submit = router.post(f"{BASE}{path}").mock(
            side_effect=[
                httpx.Response(200, json=accepted),
                httpx.Response(
                    status, json={"error": {"code": code, "message": "Fixture rejected"}, "trace_id": "error-trace"}
                ),
            ]
        )
        async with AsyncExitStack() as stack:
            if asynchronous:
                client = await stack.enter_async_context(AsyncAceDataCloud(api_token="fixture", base_url=BASE))
            else:
                client = stack.enter_context(AceDataCloud(api_token="fixture", base_url=BASE))
            invoke = getattr(client.suno, method)
            if project_write:
                with pytest.raises(ValueError, match="Idempotency-Key"):
                    rejected = invoke(**{**options, "idempotency_key": "  "})
                    if isawaitable(rejected):
                        await rejected
                assert not submit.called

            response = invoke(**options)
            if isawaitable(response):
                response = await response
            if task_id:
                terminal = {"id": task_id, "finished_at": 10, "response": result}
                poll = router.post(f"{BASE}/suno/tasks").respond(200, json=terminal)
                assert isinstance(response, AsyncTaskHandle if asynchronous else TaskHandle)
                assert response.id == task_id
                completed = response.wait()
                if isawaitable(completed):
                    completed = await completed
                assert completed == terminal
                assert response.done
                assert poll.call_count == 1
                poll_request = poll.calls.last.request
                assert json.loads(poll_request.content) == {"action": "retrieve", "id": task_id}
                assert poll_request.headers["Authorization"] == "Bearer fixture"
                assert "Idempotency-Key" not in poll_request.headers
            else:
                assert response == result

            with pytest.raises(error_type) as caught:
                rejected_options = {**options, "idempotency_key": error_key} if project_write else options
                rejected = invoke(**rejected_options)
                if isawaitable(rejected):
                    await rejected
            assert (caught.value.status_code, caught.value.code, caught.value.trace_id) == (status, code, "error-trace")

        assert submit.call_count == 2
        for index, call in enumerate(submit.calls):
            assert json.dumps(json.loads(call.request.content), sort_keys=True) == json.dumps(wire_body, sort_keys=True)
            assert call.request.headers["Authorization"] == "Bearer fixture"
            assert call.request.headers.get("Idempotency-Key") == (key, error_key)[index]


def test_suno_custom_generation_with_omitted_async_is_terminal() -> None:
    response = {
        "success": True,
        "task_id": "immediate-song",
        "data": [{"id": "audio-fixture", "audio_url": f"{BASE}/song.mp3"}],
    }
    with respx.mock() as router, AceDataCloud(api_token="fixture", base_url=BASE) as client:
        submit = router.post(f"{BASE}{MODELS}").respond(200, json=response)
        handle = client.suno.generate_with_custom_model(id=MODEL["id"], instrumental=True)
        assert handle.id == "immediate-song"
        assert handle.done
        assert handle.wait() == {"response": response}
        assert submit.call_count == 1
        assert json.loads(submit.calls.last.request.content) == {"action": "generate", **MODEL, "instrumental": True}
