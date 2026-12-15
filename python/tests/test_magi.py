import json

import httpx
import pytest

from acedatacloud import AceDataCloud
from acedatacloud._runtime.errors import TimeoutError as RequestTimeout


def test_magi_preserves_silent_output_and_polls_original_task():
    calls = []

    def respond(request):
        calls.append((request.url.host, request.url.path, json.loads(request.content)))
        return httpx.Response(
            200,
            json=[
                {"task_id": "original"},
                {"id": "original", "created_at": 1},
                {
                    "id": "original",
                    "finished_at": 2,
                    "response": {"success": True, "data": {"video_url": "https://example.com/v.mp4"}},
                },
            ][len(calls) - 1],
        )

    client = AceDataCloud(api_token="fixture")
    client._transport._client.close()
    with httpx.Client(transport=httpx.MockTransport(respond)) as http:
        client._transport._client = http
        handle = client.magi.generate(prompt="a boat", generate_audio=False)
        assert handle.wait(poll_interval=0)["response"]["success"]
    assert calls[0][:2] == ("api.acedata.cloud", "/magi/videos")
    assert calls[0][2]["generate_audio"] is False
    assert calls[1:] == [("api.acedata.cloud", "/magi/tasks", {"id": "original", "action": "retrieve"})] * 2


def test_magi_interrupted_submission_is_not_replayed():
    requests = []

    def interrupted(request):
        requests.append(request)
        raise httpx.ReadTimeout("interrupted", request=request)

    client = AceDataCloud(api_token="fixture", max_retries=2)
    client._transport._client.close()
    with httpx.Client(transport=httpx.MockTransport(interrupted)) as http:
        client._transport._client = http
        with pytest.raises(RequestTimeout):
            client.magi.generate(prompt="a boat")
    assert len(requests) == 1
