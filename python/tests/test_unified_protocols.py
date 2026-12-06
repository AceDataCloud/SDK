"""Unified protocol entrypoints preserve explicit models and HTTP contracts."""

import json

import httpx
import pytest
import respx

from acedatacloud import AceDataCloud, AsyncAceDataCloud

CASES = [
    ("completions", "/v1/chat/completions", "gemini-4-argon"),
    ("completions", "/v1/chat/completions", "gpt-4o-image"),
    ("responses", "/v1/responses", "gpt-5-pro"),
    *[
        (protocol, path, model)
        for protocol, path in [
            ("completions", "/v1/chat/completions"),
            ("responses", "/v1/responses"),
            ("messages", "/v1/messages"),
        ]
        for model in [
            "gemini-3.8-flash",
            "gemini-4-argon",
            "gemini-4-carbon",
            "gemini-4-hydrogen",
            "gemini-4-neon",
            "gpt-6.2-astra",
            "gpt-6.2-sol",
        ]
    ],
    ("completions", "/v1/chat/completions", "claude-sonnet-5-5"),
    ("messages", "/v1/messages", "claude-sonnet-5-5"),
    ("messages", "/v1/messages", "claude-opus-5-5"),
]


def options(protocol, model):
    if protocol == "responses":
        return {"model": model, "input": "Fixture", "max_output_tokens": 12}
    return {"model": model, "messages": [{"role": "user", "content": "Fixture"}], "max_tokens": 12}


def resource(client, protocol):
    return client.responses if protocol == "responses" else getattr(client.chat, protocol)


def response(stream, model):
    data = {"model": model, "type": "fixture"}
    if stream:
        return httpx.Response(
            200, text="data: " + json.dumps(data) + "\n\n", headers={"content-type": "text/event-stream"}
        )
    return httpx.Response(200, json=data)


def assert_request(route, payload, stream):
    assert len(route.calls) == 1
    request = route.calls[0].request
    assert request.headers["authorization"] == "Bearer test-token"
    assert "x-api-key" not in request.headers
    assert json.loads(request.content) == {**payload, **({"stream": True} if stream else {})}


@respx.mock
@pytest.mark.parametrize("protocol,path,model", CASES)
@pytest.mark.parametrize("stream", [False, True])
def test_unified_protocol(protocol, path, model, stream):
    route = respx.post("https://api.acedata.cloud" + path).mock(return_value=response(stream, model))
    with AceDataCloud(api_token="test-token", base_url="https://api.acedata.cloud", max_retries=0) as client:
        payload = options(protocol, model)
        result = resource(client, protocol).create(**payload, stream=stream)
        assert (list(result)[0] if stream else result) == {"model": model, "type": "fixture"}
    assert_request(route, payload, stream)


@respx.mock
@pytest.mark.asyncio
@pytest.mark.parametrize("protocol,path,model", CASES)
@pytest.mark.parametrize("stream", [False, True])
async def test_async_unified_protocol(protocol, path, model, stream):
    route = respx.post("https://api.acedata.cloud" + path).mock(return_value=response(stream, model))
    async with AsyncAceDataCloud(api_token="test-token", base_url="https://api.acedata.cloud", max_retries=0) as client:
        payload = options(protocol, model)
        result = await resource(client, protocol).create(**payload, stream=stream)
        assert ([chunk async for chunk in result][0] if stream else result) == {"model": model, "type": "fixture"}
    assert_request(route, payload, stream)


@respx.mock
@pytest.mark.parametrize(
    "protocol,path", [("completions", "/openai/chat/completions"), ("responses", "/openai/responses")]
)
def test_existing_openai_entrypoints_keep_their_paths(protocol, path):
    route = respx.post("https://api.acedata.cloud" + path).respond(200, json={})
    with AceDataCloud(api_token="test-token", base_url="https://api.acedata.cloud", max_retries=0) as client:
        target = client.openai.responses if protocol == "responses" else client.openai.chat.completions
        target.create(**options(protocol, "gpt-4.1"))
    assert_request(route, options(protocol, "gpt-4.1"), False)


GEMINI_MODEL = "gemini-4-argon"
GEMINI_BASE = "https://api.acedata.cloud"
GEMINI_BODY = {
    "contents": [
        {
            "role": "user",
            "parts": [
                {"text": "Describe this image."},
                {
                    "fileData": {
                        "mimeType": "image/png",
                        "fileUri": "https://example.test/image.png",
                    }
                },
            ],
        }
    ],
    "systemInstruction": {"parts": [{"text": "Keep it brief."}]},
    "generationConfig": {"temperature": 0, "thinkingConfig": {"includeThoughts": False}},
    "safetySettings": [],
    "tools": [{"functionDeclarations": [{"name": "fixture_tool"}]}],
    "toolConfig": {"functionCallingConfig": {"mode": "AUTO"}},
}
GEMINI_RESULT = {
    "candidates": [{"content": {"role": "model", "parts": [{"text": "A paper boat."}]}, "finishReason": "STOP"}]
}
GEMINI_USAGE = {"candidates": None, "usageMetadata": {"promptTokenCount": 12, "candidatesTokenCount": 4}}


def gemini_routes():
    path = f"{GEMINI_BASE}/v1/models/{GEMINI_MODEL}"
    direct = respx.post(path + ":generateContent").respond(200, json=GEMINI_RESULT)
    stream = respx.post(path + ":streamGenerateContent?alt=sse").respond(
        200,
        text=f": keep-alive\n\ndata: {json.dumps(GEMINI_RESULT)}\n\ndata: {json.dumps(GEMINI_USAGE)}\n\n",
        headers={"content-type": "text/event-stream"},
    )
    return direct, stream


def assert_gemini_requests(direct, stream):
    assert_request(direct, GEMINI_BODY, False)
    assert_request(stream, GEMINI_BODY, False)
    assert "x-goog-api-key" not in stream.calls[0].request.headers
    assert stream.calls[0].request.headers["accept"] == "text/event-stream"


@respx.mock
def test_gemini_native_json_and_sse():
    direct, stream = gemini_routes()
    with AceDataCloud(api_token="test-token", base_url=GEMINI_BASE, max_retries=0) as client:
        assert client.gemini.generate_content(model=GEMINI_MODEL, **GEMINI_BODY) == GEMINI_RESULT
        assert list(client.gemini.stream_generate_content(model=GEMINI_MODEL, **GEMINI_BODY)) == [
            GEMINI_RESULT,
            GEMINI_USAGE,
        ]
    assert_gemini_requests(direct, stream)


@respx.mock
@pytest.mark.asyncio
async def test_async_gemini_native_json_and_sse():
    direct, stream = gemini_routes()
    async with AsyncAceDataCloud(api_token="test-token", base_url=GEMINI_BASE, max_retries=0) as client:
        assert await client.gemini.generate_content(model=GEMINI_MODEL, **GEMINI_BODY) == GEMINI_RESULT
        frames = [frame async for frame in client.gemini.stream_generate_content(model=GEMINI_MODEL, **GEMINI_BODY)]
        assert frames == [GEMINI_RESULT, GEMINI_USAGE]
    assert_gemini_requests(direct, stream)
