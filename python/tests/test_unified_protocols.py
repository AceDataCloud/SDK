"""Unified protocol entrypoints preserve explicit models and HTTP contracts."""

import json

import httpx
import pytest
import respx

from acedatacloud import AceDataCloud, AsyncAceDataCloud

CASES = [
    ("completions", "/v1/chat/completions", "gemini-4-argon"),
    ("completions", "/v1/chat/completions", "gpt-4o"),
    ("responses", "/v1/responses", "gpt-5.4-pro"),
    *[
        (protocol, path, model)
        for protocol, path in [
            ("completions", "/v1/chat/completions"),
            ("responses", "/v1/responses"),
            ("messages", "/v1/messages"),
        ]
        for model in [
            "claude-opus-5-6",
            "claude-sonnet-5-6",
            "gemini-helium",
            "deepseek-v4.1-flash-1214",
            "MiniMax-M4",
            "gemini-3.8-flash",
            "gemini-4-argon",
            "gemini-4-carbon",
            "gemini-4-hydrogen",
            "gemini-4-neon",
            "gpt-6.3-astra",
            "gpt-6.2-astra",
            "gpt-6.2-sol",
            "glm-5.4",
            "glm-5.3-flash",
            "glm-5.3-flashx",
        ]
    ],
    ("completions", "/v1/chat/completions", "claude-sonnet-5-5"),
    ("messages", "/v1/messages", "claude-sonnet-5-5"),
    ("messages", "/v1/messages", "claude-opus-5-5"),
]


def options(protocol, model):
    if protocol == "responses":
        return {"model": model, "input": "Fixture", "max_output_tokens": 12}
    if protocol == "completions" and model == "MiniMax-M4":
        return {
            "model": model,
            "messages": [{"role": "user", "content": "Fixture"}],
            "max_completion_tokens": 120,
            "reasoning_effort": "low",
        }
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


OMNI_INPUTS = [
    {"duration": 3, "resolution": "360p"},
    {
        "duration": 15,
        "resolution": "4K",
        "generation_type": "reference",
        "image_urls": ["https://example.test/frame.png"],
    },
    {"generation_type": "edit", "video_urls": ["https://example.test/input.mp4"]},
    {"duration": 10, "generation_type": "extend", "video_urls": ["https://example.test/input.mp4"]},
]
OMNI_PENDING = {"id": "omni-task", "response": {"data": [{"state": "pending", "video_url": None}]}}
OMNI_COMPLETED = {
    "id": "omni-task",
    "response": {"success": True, "data": [{"state": "succeeded", "video_url": "https://example.test/out.mp4"}]},
}


def omni_routes():
    submit = respx.post("https://api.acedata.cloud/gemini/videos").respond(200, json={"task_id": "omni-task"})
    query = respx.post("https://api.acedata.cloud/gemini/tasks").mock(
        side_effect=[httpx.Response(200, json=OMNI_PENDING), httpx.Response(200, json=OMNI_COMPLETED)]
    )
    return submit, query


def assert_omni_requests(submit, query, fields):
    assert_request(submit, {"model": "omni-1.2-flash", "prompt": "Fixture", "async": True, **fields}, False)
    assert len(query.calls) == 2
    for call in query.calls:
        assert json.loads(call.request.content) == {"action": "retrieve", "id": "omni-task"}


@respx.mock
@pytest.mark.parametrize("fields", OMNI_INPUTS)
def test_omni_video_original_task(fields):
    submit, query = omni_routes()
    with AceDataCloud(api_token="test-token", base_url="https://api.acedata.cloud", max_retries=0) as client:
        handle = client.video.generate(
            provider="gemini", model="omni-1.2-flash", prompt="Fixture", async_=True, **fields
        )
        assert handle.id == "omni-task"
        assert handle.get() == OMNI_PENDING
        assert handle.get() == OMNI_COMPLETED
        assert handle.urls() == ["https://example.test/out.mp4"]
    assert_omni_requests(submit, query, fields)


@respx.mock
@pytest.mark.asyncio
@pytest.mark.parametrize("fields", OMNI_INPUTS)
async def test_async_omni_video_original_task(fields):
    submit, query = omni_routes()
    async with AsyncAceDataCloud(api_token="test-token", base_url="https://api.acedata.cloud", max_retries=0) as client:
        handle = await client.video.generate(
            provider="gemini", model="omni-1.2-flash", prompt="Fixture", async_=True, **fields
        )
        assert handle.id == "omni-task"
        assert await handle.get() == OMNI_PENDING
        assert await handle.get() == OMNI_COMPLETED
        assert handle.urls() == ["https://example.test/out.mp4"]
    assert_omni_requests(submit, query, fields)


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


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    "model,size",
    [
        ("gemini-3.1-flash-lite-image", "1024px"),
        ("gemini-nano-banana-2.1", "4K"),
        ("gemini-nano-banana-3", "8K"),
    ],
)
@respx.mock
@pytest.mark.asyncio
async def test_gemini_native_image_contract(asynchronous, model, size):
    body = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": "Make the mug blue."},
                    {"inlineData": {"mimeType": "image/png", "data": "aW5wdXQ="}},
                ],
            },
        ],
        "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"imageSize": size}},
    }
    image = {"inlineData": {"mimeType": "image/png", "data": "b3V0cHV0"}, "thoughtSignature": "Zml4dHVyZQ=="}
    expected = {"candidates": [{"content": {"role": "model", "parts": [image]}}]}
    route = respx.post(f"{GEMINI_BASE}/v1/models/{model}:generateContent").respond(200, json=expected)

    if asynchronous:
        async with AsyncAceDataCloud(api_token="test-token", base_url=GEMINI_BASE, max_retries=0) as client:
            result = await client.gemini.generate_content(model=model, **body)
    else:
        with AceDataCloud(api_token="test-token", base_url=GEMINI_BASE, max_retries=0) as client:
            result = client.gemini.generate_content(model=model, **body)
    assert result == expected
    assert_request(route, body, False)
