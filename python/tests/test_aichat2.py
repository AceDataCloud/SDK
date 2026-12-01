import json

import httpx
import pytest
import respx

from acedatacloud import AceDataCloud, AiChatV2Request, AsyncAceDataCloud

BASE = "https://api.acedata.cloud"
V2 = BASE + "/aichat2/conversations"


@respx.mock
def test_v2_json_and_original_conversation():
    old = respx.post(BASE + "/aichat/conversations").respond(200, json={"id": "original-v1"})
    new = respx.post(V2).mock(
        side_effect=[httpx.Response(200, json={"id": "original-v2"}), httpx.Response(200, json={"answer": "fixture"})]
    )
    request: AiChatV2Request = {
        "model": "gpt-4.1",
        "message": [
            {"type": "text", "text": "fixture"},
            {"type": "image_url", "image_url": {"url": "https://example.test/a"}},
        ],
        "async_": True,
        "stateful": False,
        "allowed_mcp_servers": [],
    }
    with AceDataCloud(api_token="fixture-token", base_url=BASE) as sdk:
        assert sdk.aichat.create(model="gpt-4.1", question="fixture")["id"] == "original-v1"
        returned = sdk.aichat2.create(request)
        assert sdk.aichat2.create({"action": "retrieve", "id": returned["id"]}) == {"answer": "fixture"}
    assert old.called
    assert "async_" in request
    expected = dict(request)
    expected["async"] = expected.pop("async_")
    actual = [json.loads(call.request.content) for call in new.calls]
    assert actual == [expected, {"action": "retrieve", "id": "original-v2"}]
    assert all(call.request.headers["authorization"] == "Bearer fixture-token" for call in new.calls)


@respx.mock
@pytest.mark.asyncio
async def test_v2_async_client_streams_structured_events_and_can_read_batch():
    batch: AiChatV2Request = {"action": "retrieve_batch", "offset": 0, "model_group": "mimo"}
    route = respx.post(V2).mock(
        side_effect=[
            httpx.Response(200, json={"items": [], "total": 0}),
            httpx.Response(
                200,
                text='data: {"type":"text_delta","delta":"fixture"}\n\ndata: {"type":"finished"}\n\ndata: [DONE]\n\n',
                headers={"content-type": "text/event-stream"},
            ),
        ]
    )
    async with AsyncAceDataCloud(api_token="fixture-token", base_url=BASE) as sdk:
        assert await sdk.aichat2.create(batch) == {"items": [], "total": 0}
        assert [event async for event in sdk.aichat2.create_stream({"model": "gpt-4.1", "message": "fixture"})] == [
            {"type": "text_delta", "delta": "fixture"},
            {"type": "finished"},
        ]
    assert json.loads(route.calls[0].request.content) == batch
    assert route.calls[1].request.headers["accept"] == "text/event-stream"
    assert json.loads(route.calls[1].request.content) == {"model": "gpt-4.1", "message": "fixture"}
