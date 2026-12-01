import asyncio
import json
from unittest.mock import AsyncMock

import httpx
import pytest

from acedatacloud import AceDataCloud
from acedatacloud.resources.providers.suno import AsyncSuno


def test_project_write_key_and_original_async_task() -> None:
    seen: list[tuple[str, dict, str | None]] = []

    def reply(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer fixture"
        body = json.loads(request.content)
        seen.append((request.url.path, body, request.headers.get("Idempotency-Key")))
        if request.url.path == "/suno/tasks":
            return httpx.Response(200, json={"id": "original-task", "finished_at": 10.0, "response": {"success": True}})
        if body["action"] == "add_track":
            return httpx.Response(200, json={"task_id": "original-task", "trace_id": "trace-fixture"})
        return httpx.Response(200, json={"success": True, "data": {"id": "project"}})

    with AceDataCloud(api_token="fixture", base_url="https://example.test") as client:
        client._transport._client.close()
        client._transport._client = httpx.Client(transport=httpx.MockTransport(reply))
        with pytest.raises(ValueError, match="Idempotency-Key"):
            client.suno.create_project(title="Fixture", idempotency_key="   ")
        assert (
            client.suno.create_project(title="Fixture", idempotency_key="caller-project-key")["data"]["id"] == "project"
        )
        assert client.suno.get_project(id="project")["success"] is True
        task = client.suno.add_project_track(
            id="project",
            version_id="revision",
            audio_id="audio",
            gain=0.0,
            async_=False,
            idempotency_key="caller-track-key",
        )
        assert task.id == "original-task"
        assert task.wait()["response"]["success"] is True

    assert seen == [
        ("/suno/projects", {"action": "create", "title": "Fixture"}, "caller-project-key"),
        ("/suno/projects", {"action": "retrieve", "id": "project"}, None),
        (
            "/suno/projects",
            {
                "action": "add_track",
                "id": "project",
                "version_id": "revision",
                "audio_id": "audio",
                "gain": 0.0,
                "async": False,
            },
            "caller-track-key",
        ),
        ("/suno/tasks", {"action": "retrieve", "id": "original-task"}, None),
    ]


def test_async_custom_model_creation_keeps_model_identity() -> None:
    async def verify() -> None:
        transport = AsyncMock()
        transport.request.return_value = {"success": True, "id": "model", "task_id": "training", "status": "queued"}
        client = AsyncSuno(transport)
        clips = [f"https://example.test/clip-{n}.mp3" for n in range(6)]
        response = await client.create_custom_model(
            name="Fixture", audio_urls=clips, idempotency_key="caller-model-key"
        )
        assert (response["id"], response["task_id"]) == ("model", "training")
        transport.request.assert_awaited_once_with(
            "POST",
            "/suno/custom-models",
            json={"action": "create", "name": "Fixture", "audio_urls": clips},
            extra_headers={"Idempotency-Key": "caller-model-key"},
        )

    asyncio.run(verify())
