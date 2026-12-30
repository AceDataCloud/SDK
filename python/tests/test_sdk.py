"""Tests for AceDataCloud Python SDK."""

import base64
import json
from email import policy
from email.parser import BytesParser
from typing import get_args
from unittest.mock import Mock

import httpx
import pytest
import respx

from acedatacloud import AceDataCloud, AsyncAceDataCloud
from acedatacloud._runtime.errors import (
    APIError,
    AuthenticationError,
    InsufficientBalanceError,
    RateLimitError,
    ValidationError,
)


@pytest.fixture
def client():
    c = AceDataCloud(api_token="test-token", base_url="https://api.acedata.cloud", max_retries=0)
    yield c
    c.close()


@pytest.fixture
def async_client():
    return AsyncAceDataCloud(api_token="test-token", base_url="https://api.acedata.cloud", max_retries=0)


@pytest.fixture(
    params=[
        {"model": "gpt-5.5", "question": "Hello"},
        {"action": "chat", "model": "gpt-5.5", "question": "Hello", "stateful": True},
        {"action": "retrieve", "id": "conversation-id"},
        {"action": "retrieve_batch", "ids": ["conversation-id"]},
        {"action": "retrieve_batch", "user_id": "user-id"},
        {"action": "retrieve_batch", "application_id": "application-id"},
        {"action": "update", "id": "conversation-id", "title": "", "messages": []},
        {"action": "delete", "id": "conversation-id"},
    ]
)
def aichat_request(request):
    return request.param


def test_aichat_actions(client, aichat_request):
    transport = Mock()
    client.aichat._transport = transport
    assert client.aichat.create(**aichat_request) is transport.request.return_value
    transport.request.assert_called_once_with("POST", "/aichat/conversations", json=aichat_request)


@pytest.mark.asyncio
async def test_async_aichat_actions(async_client, aichat_request):
    from unittest.mock import AsyncMock

    transport = Mock(request=AsyncMock(return_value={}))
    async_client.aichat._transport = transport
    async with async_client:
        result = await async_client.aichat.create(**aichat_request)
    assert result is transport.request.return_value
    transport.request.assert_awaited_once_with("POST", "/aichat/conversations", json=aichat_request)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    "body",
    [
        {},
        {"model": "gpt-5.5"},
        {"question": "Hello"},
        {"action": "chat"},
        {"action": "retrieve"},
        {"action": "update"},
        {"action": "delete"},
        {"action": "retrieve_batch"},
        {"action": "Retrieve", "id": "conversation-id"},
        {"action": "share", "id": "conversation-id"},
    ],
)
@pytest.mark.asyncio
async def test_aichat_requires_action_inputs(body, asynchronous):
    from unittest.mock import AsyncMock

    from acedatacloud.resources.aichat import AiChat, AsyncAiChat

    transport = Mock(request=AsyncMock() if asynchronous else Mock())
    with pytest.raises(ValueError):
        if asynchronous:
            await AsyncAiChat(transport).create(**body)
        else:
            AiChat(transport).create(**body)
    transport.request.assert_not_called()


@pytest.mark.parametrize("operation", ["extract", "render"])
@pytest.mark.parametrize("options", [{}, {"cookies": [], "bypass_cache": False, "cache_ttl_seconds": 0}])
def test_webextrator_cache_options(client, operation, options):
    transport = Mock()
    transport.request.return_value = {}
    client.webextrator._transport = transport
    getattr(client.webextrator, operation)(url="https://example.com", **options)
    transport.request.assert_called_once_with(
        "POST", f"/webextrator/{operation}", json={"url": "https://example.com", **options}
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("operation", ["extract", "render"])
async def test_async_webextrator_cookies_and_cache(async_client, operation):
    from unittest.mock import AsyncMock

    cookies = [{"name": "session", "value": "test", "domain": "example.com", "httpOnly": True, "sameSite": "Lax"}]
    transport = Mock(request=AsyncMock(return_value={}))
    async_client.webextrator._transport = transport
    async with async_client:
        await getattr(async_client.webextrator, operation)(
            url="https://example.com", cookies=cookies, bypass_cache=True, cache_ttl_seconds=0, timeout=1, delay=0
        )
    transport.request.assert_awaited_once_with(
        "POST",
        f"/webextrator/{operation}",
        json={
            "url": "https://example.com",
            "cookies": cookies,
            "bypass_cache": True,
            "cache_ttl_seconds": 0,
            "timeout": 1,
            "delay": 0,
        },
    )


@respx.mock
@pytest.mark.parametrize("persona_id", [None, "voice-persona"])
def test_suno_upload_persona(client, persona_id):
    route = respx.post("https://api.acedata.cloud/suno/upload").respond(200, json={})

    client.suno.upload(audio_url="https://example.com/song.mp3", persona_id=persona_id)

    expected = {"audio_url": "https://example.com/song.mp3"}
    if persona_id is not None:
        expected["persona_id"] = persona_id
    assert json.loads(route.calls.last.request.content) == expected
    assert len(respx.calls) == 1


@respx.mock
@pytest.mark.asyncio
@pytest.mark.parametrize("persona_id", [None, "voice-persona"])
async def test_async_suno_upload_persona(async_client, persona_id):
    route = respx.post("https://api.acedata.cloud/suno/upload").respond(200, json={})

    async with async_client:
        await async_client.suno.upload(audio_url="https://example.com/song.mp3", persona_id=persona_id)

    expected = {"audio_url": "https://example.com/song.mp3"}
    if persona_id is not None:
        expected["persona_id"] = persona_id
    assert json.loads(route.calls.last.request.content) == expected
    assert len(respx.calls) == 1


@respx.mock
@pytest.mark.parametrize("retryable", [None, False, True, "true", 1])
@pytest.mark.parametrize("status", [400, 429, 503])
def test_suno_retries_only_explicit_permission(monkeypatch, retryable, status):
    monkeypatch.setattr("acedatacloud._runtime.transport._backoff_delay", lambda _: 0)
    body = {"error": {"code": "api_error", "message": "Fixture"}}
    if retryable is not None:
        body["error"]["retryable"] = retryable
    route = respx.post("https://api.acedata.cloud/suno/audios").respond(status, json=body)
    with AceDataCloud(api_token="test-token", base_url="https://api.acedata.cloud", max_retries=2) as sdk:
        with pytest.raises(APIError) as exc:
            sdk.suno.generate(prompt="A song")
    assert exc.value.body == body
    assert len(route.calls) == (3 if retryable is True else 1)
    assert all(call.request.content == route.calls[0].request.content for call in route.calls)


@respx.mock
@pytest.mark.asyncio
@pytest.mark.parametrize("retryable", [None, False, True, "true", 1])
async def test_async_suno_retries_only_explicit_permission(monkeypatch, retryable):
    monkeypatch.setattr("acedatacloud._runtime.transport._backoff_delay", lambda _: 0)
    body = {"error": {"code": "api_error", "message": "Fixture"}}
    if retryable is not None:
        body["error"]["retryable"] = retryable
    route = respx.post("https://api.acedata.cloud/suno/audios").respond(503, json=body)
    async with AsyncAceDataCloud(api_token="test-token", base_url="https://api.acedata.cloud", max_retries=2) as sdk:
        with pytest.raises(APIError):
            await sdk.suno.generate(prompt="A song")
    assert len(route.calls) == (3 if retryable is True else 1)


@respx.mock
@pytest.mark.parametrize("error_type", [httpx.ReadTimeout, httpx.ConnectError])
def test_suno_does_not_retry_lost_submissions(error_type):
    from acedatacloud._runtime.errors import TimeoutError, TransportError

    route = respx.post("https://api.acedata.cloud/suno/audios").mock(side_effect=error_type("Fixture"))
    with AceDataCloud(api_token="test-token", base_url="https://api.acedata.cloud") as sdk:
        with pytest.raises((TimeoutError, TransportError)):
            sdk.suno.generate(prompt="A song")
    assert len(route.calls) == 1


@respx.mock
@pytest.mark.asyncio
@pytest.mark.parametrize("error_type", [httpx.ReadTimeout, httpx.ConnectError])
async def test_async_suno_does_not_retry_lost_submissions(error_type):
    from acedatacloud._runtime.errors import TimeoutError, TransportError

    route = respx.post("https://api.acedata.cloud/suno/audios").mock(side_effect=error_type("Fixture"))
    async with AsyncAceDataCloud(api_token="test-token", base_url="https://api.acedata.cloud") as sdk:
        with pytest.raises((TimeoutError, TransportError)):
            await sdk.suno.generate(prompt="A song")
    assert len(route.calls) == 1


SUNO_AVAILABILITY = {
    "success": True,
    "task_id": "11111111-1111-4111-8111-111111111111",
    "trace_id": "22222222-2222-4222-8222-222222222222",
    "data": {"id": "33333333-3333-4333-8333-333333333333", "available": True},
}


@respx.mock
@pytest.mark.parametrize("available", [True, False])
def test_suno_persona_availability(client, available):
    body = {**SUNO_AVAILABILITY, "data": {**SUNO_AVAILABILITY["data"], "available": available}}
    route = respx.post("https://api.acedata.cloud/suno/availability").respond(200, json=body)
    assert client.suno.availability(persona_id=body["data"]["id"]) == body
    assert json.loads(route.calls[0].request.content) == {"persona_id": body["data"]["id"]}


@respx.mock
@pytest.mark.asyncio
async def test_async_suno_persona_availability(async_client):
    body = {**SUNO_AVAILABILITY, "data": {**SUNO_AVAILABILITY["data"], "available": False}}
    route = respx.post("https://api.acedata.cloud/suno/availability").respond(200, json=body)
    async with async_client:
        assert await async_client.suno.availability(persona_id=body["data"]["id"]) == body
    assert json.loads(route.calls[0].request.content) == {"persona_id": body["data"]["id"]}


@respx.mock
def test_suno_availability_returns_response_without_polling(client):
    route = respx.post("https://api.acedata.cloud/suno/availability").respond(200, json=SUNO_AVAILABILITY)

    result = client.suno.availability(audio_id=SUNO_AVAILABILITY["data"]["id"])

    assert result == SUNO_AVAILABILITY
    assert len(respx.calls) == 1
    assert json.loads(route.calls[0].request.content) == {"audio_id": SUNO_AVAILABILITY["data"]["id"]}
    assert route.calls[0].request.headers["Authorization"] == "Bearer test-token"


@respx.mock
@pytest.mark.asyncio
async def test_async_suno_availability_returns_response_without_polling(async_client):
    route = respx.post("https://api.acedata.cloud/suno/availability").respond(200, json=SUNO_AVAILABILITY)

    async with async_client:
        result = await async_client.suno.availability(audio_id=SUNO_AVAILABILITY["data"]["id"])

    assert result == SUNO_AVAILABILITY
    assert len(respx.calls) == 1
    assert json.loads(route.calls[0].request.content) == {"audio_id": SUNO_AVAILABILITY["data"]["id"]}
    assert route.calls[0].request.headers["Authorization"] == "Bearer test-token"


@respx.mock
@pytest.mark.parametrize("status", [500, 503])
def test_suno_availability_unknown_is_an_error_not_false(client, status):
    body = {
        "error": {"code": "availability_unknown", "message": "Availability could not be confirmed."},
        "trace_id": "test-trace",
    }
    respx.post("https://api.acedata.cloud/suno/availability").respond(status, json=body)

    with pytest.raises(APIError) as exc:
        client.suno.availability(audio_id=SUNO_AVAILABILITY["data"]["id"])

    assert exc.value.status_code == status
    assert exc.value.code == "availability_unknown"
    assert exc.value.trace_id == "test-trace"
    assert exc.value.body == body
    assert len(respx.calls) == 1


@respx.mock
@pytest.mark.asyncio
@pytest.mark.parametrize("status", [500, 503])
async def test_async_suno_availability_unknown_is_an_error_not_false(async_client, status):
    body = {
        "error": {"code": "availability_unknown", "message": "Availability could not be confirmed."},
        "trace_id": "test-trace",
    }
    respx.post("https://api.acedata.cloud/suno/availability").respond(status, json=body)

    async with async_client:
        with pytest.raises(APIError) as exc:
            await async_client.suno.availability(audio_id=SUNO_AVAILABILITY["data"]["id"])

    assert exc.value.status_code == status
    assert exc.value.code == "availability_unknown"
    assert exc.value.trace_id == "test-trace"
    assert exc.value.body == body
    assert len(respx.calls) == 1


@respx.mock
def test_default_api_base_uses_x402_host():
    route = respx.post("https://x402.acedata.cloud/openai/chat/completions").mock(
        return_value=httpx.Response(200, json={"choices": []})
    )
    client = AceDataCloud(api_token="test-token", max_retries=0)

    client.openai.chat.completions.create(model="test", messages=[])

    assert route.called
    client.close()


@respx.mock
@pytest.mark.asyncio
async def test_async_default_api_base_uses_x402_host():
    route = respx.post("https://x402.acedata.cloud/openai/chat/completions").mock(
        return_value=httpx.Response(200, json={"choices": []})
    )
    client = AsyncAceDataCloud(api_token="test-token", max_retries=0)

    await client.openai.chat.completions.create(model="test", messages=[])

    assert route.called
    await client.close()


@respx.mock
def test_x402_payment_retry_does_not_use_retry_budget():
    payment_handler = Mock(return_value={"headers": {"X-Payment": "signed-payment"}})
    route = respx.post("https://x402.acedata.cloud/openai/chat/completions").mock(
        side_effect=[
            httpx.Response(402, json={"accepts": [{"network": "base", "scheme": "exact"}]}),
            httpx.Response(200, json={"choices": []}),
        ]
    )
    client = AceDataCloud(payment_handler=payment_handler, max_retries=0)

    client.openai.chat.completions.create(model="test", messages=[])

    assert route.call_count == 2
    assert route.calls.last.request.headers["X-Payment"] == "signed-payment"
    client.close()


@respx.mock
@pytest.mark.parametrize("network", ["eip155:8453", "eip155:42161"])
def test_x402_payment_retry_parses_payment_required_header(network):
    required = {
        "x402Version": 2,
        "accepts": [{"network": network, "scheme": "exact", "amount": "1"}],
    }
    encoded = base64.b64encode(json.dumps(required).encode()).decode()
    payment_handler = Mock(return_value={"headers": {"PAYMENT-SIGNATURE": "signed-payment"}})
    route = respx.post("https://x402.acedata.cloud/openai/chat/completions").mock(
        side_effect=[
            httpx.Response(
                402,
                content=b"",
                headers={"PAYMENT-REQUIRED": encoded},
            ),
            httpx.Response(200, json={"choices": []}),
        ]
    )
    client = AceDataCloud(payment_handler=payment_handler, max_retries=0)

    client.openai.chat.completions.create(model="test", messages=[])

    assert payment_handler.call_args.args[0]["accepts"] == required["accepts"]
    assert route.calls.last.request.headers["PAYMENT-SIGNATURE"] == "signed-payment"
    client.close()


@respx.mock
def test_x402_paid_request_is_not_retried_with_same_signature():
    payment_handler = Mock(return_value={"headers": {"X-Payment": "signed-payment"}})
    route = respx.post("https://x402.acedata.cloud/openai/chat/completions").mock(
        side_effect=[
            httpx.Response(402, json={"accepts": [{"network": "base", "scheme": "exact"}]}),
            httpx.Response(500, json={"error": {"message": "upstream failed"}}),
            httpx.Response(200, json={"choices": []}),
        ]
    )
    client = AceDataCloud(payment_handler=payment_handler, max_retries=2)

    with pytest.raises(APIError, match="upstream failed"):
        client.openai.chat.completions.create(model="test", messages=[])

    assert route.call_count == 2
    client.close()


@pytest.mark.parametrize("body", [None, [], "error", {"accepts": "base"}, {"accepts": [None]}])
@respx.mock
def test_x402_rejects_malformed_payment_requirement_shapes(body):
    payment_handler = Mock(return_value={"headers": {"X-Payment": "signed-payment"}})
    respx.post("https://x402.acedata.cloud/openai/chat/completions").mock(return_value=httpx.Response(402, json=body))
    client = AceDataCloud(payment_handler=payment_handler, max_retries=0)

    with pytest.raises(APIError) as exc_info:
        client.openai.chat.completions.create(model="test", messages=[])

    assert exc_info.value.code == "invalid_402"
    payment_handler.assert_not_called()
    client.close()


@respx.mock
def test_x402_payment_handler_supports_streaming():
    payment_handler = Mock(return_value={"headers": {"X-Payment": "signed-payment"}})
    route = respx.post("https://x402.acedata.cloud/openai/chat/completions").mock(
        side_effect=[
            httpx.Response(402, json={"accepts": [{"network": "base", "scheme": "exact"}]}),
            httpx.Response(200, text='data: {"delta":"ok"}\n\ndata: [DONE]\n\n'),
        ]
    )
    client = AceDataCloud(payment_handler=payment_handler, max_retries=0)

    chunks = list(client.openai.chat.completions.create(model="test", messages=[], stream=True))

    assert chunks == [{"delta": "ok"}]
    assert route.call_count == 2
    assert route.calls.last.request.headers["X-Payment"] == "signed-payment"
    client.close()


@respx.mock
@pytest.mark.asyncio
async def test_async_x402_payment_handler_supports_streaming():
    async def payment_handler(_context):
        return {"headers": {"X-Payment": "signed-payment"}}

    route = respx.post("https://x402.acedata.cloud/openai/chat/completions").mock(
        side_effect=[
            httpx.Response(402, json={"accepts": [{"network": "base", "scheme": "exact"}]}),
            httpx.Response(200, text='data: {"delta":"ok"}\n\ndata: [DONE]\n\n'),
        ]
    )
    client = AsyncAceDataCloud(payment_handler=payment_handler, max_retries=0)

    stream = await client.openai.chat.completions.create(model="test", messages=[], stream=True)
    chunks = [chunk async for chunk in stream]

    assert chunks == [{"delta": "ok"}]
    assert route.call_count == 2
    assert route.calls.last.request.headers["X-Payment"] == "signed-payment"
    await client.close()


@pytest.mark.parametrize(
    ("operation", "stream"),
    [(operation, stream) for operation in ("completions", "responses", "messages") for stream in (False, True)]
    + [("aichat", False)],
)
@respx.mock
@pytest.mark.parametrize(
    "model", ["gpt-5.6-sol-fast", "gpt-6.1-terra", "gpt-6.3-astra", "gpt-6.2-astra", "gpt-6.2-sol"]
)
def test_compatible_model_passthrough(client, operation, stream, model):
    from acedatacloud import AiChatModel

    assert model in get_args(AiChatModel)
    body = {"model": model}
    if operation == "responses":
        path = "/openai/responses"
        create = client.openai.responses.create
        body["input"] = "Hello"
    elif operation == "aichat":
        path = "/aichat/conversations"
        create = client.aichat.create
        body["question"] = "Hello"
    else:
        path = "/openai/chat/completions" if operation == "completions" else "/v1/messages"
        create = client.openai.chat.completions.create if operation == "completions" else client.chat.messages.create
        body["messages"] = [{"role": "user", "content": "Hello"}]
        if operation == "messages":
            body["max_tokens"] = 64
    if stream:
        body["stream"] = True
    route = respx.post(f"https://api.acedata.cloud{path}").mock(
        return_value=httpx.Response(200, text="", headers={"content-type": "text/event-stream"})
        if stream
        else httpx.Response(200, json={})
    )

    result = create(**body)
    if stream:
        assert list(result) == []

    assert route.call_count == 1
    assert json.loads(route.calls.last.request.content) == body


@pytest.mark.parametrize(
    ("operation", "stream"),
    [(operation, stream) for operation in ("completions", "responses", "messages") for stream in (False, True)]
    + [("aichat", False)],
)
@respx.mock
@pytest.mark.asyncio
@pytest.mark.parametrize("model", ["gpt-5.6-sol-fast", "gpt-6.3-astra", "gpt-6.2-astra", "gpt-6.2-sol"])
async def test_async_compatible_model_passthrough(async_client, operation, stream, model):
    body = {"model": model}
    if operation == "responses":
        path = "/openai/responses"
        create = async_client.openai.responses.create
        body["input"] = "Hello"
    elif operation == "aichat":
        path = "/aichat/conversations"
        create = async_client.aichat.create
        body["question"] = "Hello"
    else:
        path = "/openai/chat/completions" if operation == "completions" else "/v1/messages"
        create = (
            async_client.openai.chat.completions.create
            if operation == "completions"
            else async_client.chat.messages.create
        )
        body["messages"] = [{"role": "user", "content": "Hello"}]
        if operation == "messages":
            body["max_tokens"] = 64
    if stream:
        body["stream"] = True
    route = respx.post(f"https://api.acedata.cloud{path}").mock(
        return_value=httpx.Response(200, text="", headers={"content-type": "text/event-stream"})
        if stream
        else httpx.Response(200, json={})
    )

    try:
        result = await create(**body)
        if stream:
            assert [chunk async for chunk in result] == []
    finally:
        await async_client.close()

    assert route.call_count == 1
    assert json.loads(route.calls.last.request.content) == body


@pytest.fixture(
    params=[
        ("claude-opus-5-5", {"n": 1, "tool_choice": "auto"}),
        ("gemini-4-argon", {"max_tokens": 32768}),
        ("kimi-k3.1-pro", {"reasoning_effort": "low"}),
        ("kimi-k3.1-pro", {"reasoning_effort": "high"}),
        ("kimi-k3.1-pro", {"reasoning_effort": "max"}),
        ("kimi-k3", {"reasoning_effort": "max"}),
    ]
)
def public_chat_body(request):
    model, options = request.param
    return {"model": model, "messages": [{"role": "user", "content": "Hello"}], **options}


@pytest.mark.parametrize("stream", [False, True])
@respx.mock
def test_public_chat_models_passthrough(client, public_chat_body, stream):
    route = respx.post("https://api.acedata.cloud/openai/chat/completions").mock(
        return_value=httpx.Response(200, text="", headers={"content-type": "text/event-stream"})
        if stream
        else httpx.Response(200, json={})
    )
    result = client.openai.chat.completions.create(**public_chat_body, stream=stream)
    if stream:
        assert list(result) == []
    assert route.call_count == 1
    assert json.loads(route.calls.last.request.content) == {
        **public_chat_body,
        **({"stream": True} if stream else {}),
    }


@pytest.mark.parametrize("stream", [False, True])
@respx.mock
@pytest.mark.asyncio
async def test_async_public_chat_models_passthrough(async_client, public_chat_body, stream):
    route = respx.post("https://api.acedata.cloud/openai/chat/completions").mock(
        return_value=httpx.Response(200, text="", headers={"content-type": "text/event-stream"})
        if stream
        else httpx.Response(200, json={})
    )
    try:
        result = await async_client.openai.chat.completions.create(**public_chat_body, stream=stream)
        if stream:
            assert [chunk async for chunk in result] == []
    finally:
        await async_client.close()
    assert route.call_count == 1
    assert json.loads(route.calls.last.request.content) == {
        **public_chat_body,
        **({"stream": True} if stream else {}),
    }


@pytest.fixture(params=["completions", "responses", "messages"])
def chat_usage_case(request):
    operation = request.param
    if operation == "completions":
        usage = {"prompt_tokens": 100, "completion_tokens": 5, "prompt_tokens_details": {"cached_tokens": 40}}
        path = "/openai/chat/completions"
    elif operation == "responses":
        usage = {"input_tokens": 100, "output_tokens": 5, "input_tokens_details": {"cached_tokens": 40}}
        path = "/openai/responses"
    else:
        usage = {
            "input_tokens": 60,
            "output_tokens": 5,
            "cache_read_input_tokens": 40,
            "cache_creation_input_tokens": 10,
        }
        path = "/v1/messages"
    usage["cost"] = {"amount": 0.0123, "currency": "Credits", "list_amount": 0.0246}
    return operation, path, usage


@pytest.mark.parametrize("stream", [False, True])
@respx.mock
def test_chat_usage_is_not_recalculated(client, chat_usage_case, stream):
    operation, path, usage = chat_usage_case
    payload = {"usage": usage}
    if stream and operation == "responses":
        payload = {"type": "response.completed", "response": payload}
    elif stream and operation == "messages":
        payload = {"type": "message_delta", "usage": usage}
    respx.post(f"https://api.acedata.cloud{path}").mock(
        return_value=httpx.Response(200, text=f"data: {json.dumps(payload)}\n\n")
        if stream
        else httpx.Response(200, json=payload)
    )
    if operation == "responses":
        result = client.openai.responses.create(model="gpt-5.6-sol-fast", input="Hello", stream=stream)
    else:
        create = client.openai.chat.completions.create if operation == "completions" else client.chat.messages.create
        result = create(model="gpt-5.6-sol-fast", messages=[], stream=stream)
    assert (list(result) if stream else result) == ([payload] if stream else payload)


@pytest.mark.parametrize("stream", [False, True])
@respx.mock
@pytest.mark.asyncio
async def test_async_chat_usage_is_not_recalculated(async_client, chat_usage_case, stream):
    operation, path, usage = chat_usage_case
    payload = {"usage": usage}
    if stream and operation == "responses":
        payload = {"type": "response.completed", "response": payload}
    elif stream and operation == "messages":
        payload = {"type": "message_delta", "usage": usage}
    respx.post(f"https://api.acedata.cloud{path}").mock(
        return_value=httpx.Response(200, text=f"data: {json.dumps(payload)}\n\n")
        if stream
        else httpx.Response(200, json=payload)
    )
    try:
        if operation == "responses":
            result = await async_client.openai.responses.create(model="gpt-5.6-sol-fast", input="Hello", stream=stream)
        else:
            create = (
                async_client.openai.chat.completions.create
                if operation == "completions"
                else async_client.chat.messages.create
            )
            result = await create(model="gpt-5.6-sol-fast", messages=[], stream=stream)
        assert ([chunk async for chunk in result] if stream else result) == ([payload] if stream else payload)
    finally:
        await async_client.close()


# ── OpenAI Chat Completions ──────────────────────────────────────────


@respx.mock
def test_openai_chat_completions(client):
    mock_response = {
        "id": "chatcmpl-123",
        "object": "chat.completion",
        "model": "claude-sonnet-4-20250514",
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": "Hello!"},
                "finish_reason": "stop",
            }
        ],
        "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
    }
    respx.post("https://api.acedata.cloud/openai/chat/completions").mock(
        return_value=httpx.Response(200, json=mock_response)
    )

    result = client.openai.chat.completions.create(
        model="claude-sonnet-4-20250514",
        messages=[{"role": "user", "content": "Hi"}],
    )
    assert result["choices"][0]["message"]["content"] == "Hello!"
    assert result["usage"]["total_tokens"] == 15


# ── OpenAI Responses ─────────────────────────────────────────────────


@respx.mock
def test_openai_responses(client):
    mock_response = {
        "id": "resp-123",
        "output": [{"type": "message", "content": [{"type": "output_text", "text": "Hi there"}]}],
    }
    respx.post("https://api.acedata.cloud/openai/responses").mock(return_value=httpx.Response(200, json=mock_response))

    result = client.openai.responses.create(
        model="gpt-4o",
        input="Hello",
    )
    assert result["id"] == "resp-123"


@pytest.mark.parametrize(
    "model",
    [
        "gpt-image-2.5-flare:reverse",
        "gpt-image-2.6-flare:reverse",
        "gpt-image-2.5-sunburst:reverse",
        "gpt-image-2.6-sunburst:reverse",
        "gpt-image-2.5-flare:official",
        "gpt-image-2.6-flare:official",
        "gpt-image-2.5-sunburst:official",
        "gpt-image-2.6-sunburst:official",
        "nano-banana-2.1",
    ],
)
@respx.mock
def test_openai_images_support_public_models(client, model):
    from acedatacloud.resources.openai_compat import OpenAIImageModel

    assert model in get_args(OpenAIImageModel)
    generation = respx.post("https://api.acedata.cloud/openai/images/generations").mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    edit = respx.post("https://api.acedata.cloud/openai/images/edits").mock(
        return_value=httpx.Response(200, json={"data": []})
    )

    client.openai.images.generate(prompt="A cat", model=model)
    client.openai.images.edit(image="https://example.com/cat.png", prompt="Add a hat", model=model)

    assert generation.calls.last.request.content == (f'{{"prompt":"A cat","model":"{model}"}}'.encode())
    assert edit.calls.last.request.content == (
        f'{{"image":"https://example.com/cat.png","prompt":"Add a hat","model":"{model}"}}'.encode()
    )


@respx.mock
@pytest.mark.parametrize("quality", ["xhigh", "max"])
@pytest.mark.parametrize(
    "model",
    [
        "gpt-image-2.5-flare",
        "gpt-image-2.6-flare",
        "gpt-image-2.5-sunburst",
        "gpt-image-2.6-sunburst",
        "gpt-image-2.5-flare:reverse",
        "gpt-image-2.6-flare:reverse",
        "gpt-image-2.5-sunburst:reverse",
        "gpt-image-2.6-sunburst:reverse",
        "gpt-image-2.5-flare:official",
        "gpt-image-2.6-flare:official",
        "gpt-image-2.5-sunburst:official",
        "gpt-image-2.6-sunburst:official",
    ],
)
def test_openai_image_quality_pass_through(client, model, quality):
    for operation, path in [("generate", "generations"), ("edit", "edits")]:
        route = respx.post(f"https://api.acedata.cloud/openai/images/{path}").respond(200, json={})
        options = {"model": model, "prompt": "A vase", "quality": quality}
        if operation == "edit":
            options["image"] = "https://example.com/vase.png"
        getattr(client.openai.images, operation)(**options)
        assert json.loads(route.calls.last.request.content) == options
    assert len(respx.calls) == 2


@respx.mock
@pytest.mark.asyncio
@pytest.mark.parametrize("quality", ["xhigh", "max"])
@pytest.mark.parametrize(
    "model",
    [
        "gpt-image-2.5-flare:official",
        "gpt-image-2.5-flare:reverse",
        "gpt-image-2.5-sunburst:reverse",
        "gpt-image-2.6-flare:official",
        "gpt-image-2.6-flare:reverse",
        "gpt-image-2.6-sunburst:reverse",
    ],
)
async def test_async_openai_image_quality_pass_through(async_client, quality, model):
    async with async_client:
        for operation, path in [("generate", "generations"), ("edit", "edits")]:
            route = respx.post(f"https://api.acedata.cloud/openai/images/{path}").respond(200, json={})
            options = {"model": model, "prompt": "A vase", "quality": quality}
            if operation == "edit":
                options["image"] = "https://example.com/vase.png"
            await getattr(async_client.openai.images, operation)(**options)
            assert json.loads(route.calls.last.request.content) == options
    assert len(respx.calls) == 2


@respx.mock
@pytest.mark.asyncio
async def test_async_openai_images_support_nano_banana_21(async_client):
    generation = respx.post("https://api.acedata.cloud/openai/images/generations").mock(
        return_value=httpx.Response(200, json={})
    )
    edit = respx.post("https://api.acedata.cloud/openai/images/edits").mock(return_value=httpx.Response(200, json={}))
    try:
        await async_client.openai.images.generate(prompt="A vase", model="nano-banana-2.1")
        await async_client.openai.images.edit(
            image="https://example.com/vase.png", prompt="Change the color", model="nano-banana-2.1"
        )
        assert json.loads(generation.calls.last.request.content) == {"prompt": "A vase", "model": "nano-banana-2.1"}
        assert json.loads(edit.calls.last.request.content) == {
            "image": "https://example.com/vase.png",
            "prompt": "Change the color",
            "model": "nano-banana-2.1",
        }
    finally:
        await async_client.close()


@pytest.mark.parametrize("model", ["text-embedding-3-small", "text-embedding-3-large"])
@respx.mock
def test_openai_embeddings(client, model):
    route = respx.post("https://api.acedata.cloud/openai/embeddings").mock(return_value=httpx.Response(200, json={}))
    body = {"model": model, "input": ["Hello!", "Goodbye!"], "encoding_format": "base64", "dimensions": 256}

    client.openai.embeddings.create(**body)

    assert json.loads(route.calls.last.request.content) == body


@pytest.mark.parametrize("model", ["text-embedding-3-small", "text-embedding-3-large"])
@respx.mock
@pytest.mark.asyncio
async def test_async_openai_embeddings(async_client, model):
    route = respx.post("https://api.acedata.cloud/openai/embeddings").mock(return_value=httpx.Response(200, json={}))
    body = {"model": model, "input": "Hello!"}
    try:
        await async_client.openai.embeddings.create(**body)
    finally:
        await async_client.close()

    assert json.loads(route.calls.last.request.content) == body


# ── Chat Messages (Claude Native) ────────────────────────────────────


@pytest.mark.parametrize("stream", [False, True])
@respx.mock
def test_fable_52_messages_options(client, stream):
    route = respx.post("https://api.acedata.cloud/v1/messages").mock(
        return_value=httpx.Response(200, text="", headers={"content-type": "text/event-stream"})
        if stream
        else httpx.Response(200, json={})
    )
    body = {
        "model": "claude-fable-5-2",
        "messages": [],
        "max_tokens": 4096,
        "output_config": {"effort": "high"},
        "tool_choice": {"type": "auto"},
    }

    result = client.chat.messages.create(**body, stream=stream)
    if stream:
        assert list(result) == []
    assert route.call_count == 1
    assert json.loads(route.calls.last.request.content) == {**body, **({"stream": True} if stream else {})}


@pytest.mark.asyncio
@pytest.mark.parametrize("stream", [False, True])
@respx.mock
async def test_async_fable_52_messages_options(stream):
    route = respx.post("https://api.acedata.cloud/v1/messages").mock(
        return_value=httpx.Response(200, text="", headers={"content-type": "text/event-stream"})
        if stream
        else httpx.Response(200, json={})
    )
    body = {
        "model": "claude-fable-5-2",
        "messages": [],
        "max_tokens": 4096,
        "output_config": {"effort": "high"},
        "tool_choice": {"type": "auto"},
    }

    async with AsyncAceDataCloud(api_token="test-token", base_url="https://api.acedata.cloud") as client:
        result = await client.chat.messages.create(**body, stream=stream)
        if stream:
            assert [chunk async for chunk in result] == []
    assert route.call_count == 1
    assert json.loads(route.calls.last.request.content) == {**body, **({"stream": True} if stream else {})}


@respx.mock
def test_chat_messages(client):
    mock_response = {
        "id": "msg-123",
        "type": "message",
        "role": "assistant",
        "content": [{"type": "text", "text": "Hi!"}],
        "usage": {"input_tokens": 10, "output_tokens": 5},
    }
    respx.post("https://api.acedata.cloud/v1/messages").mock(return_value=httpx.Response(200, json=mock_response))

    result = client.chat.messages.create(
        model="claude-sonnet-4-20250514",
        messages=[{"role": "user", "content": "Hello"}],
        max_tokens=1024,
    )
    assert result["content"][0]["text"] == "Hi!"


@respx.mock
def test_chat_count_tokens(client):
    mock_response = {"input_tokens": 42}
    respx.post("https://api.acedata.cloud/v1/messages/count_tokens").mock(
        return_value=httpx.Response(200, json=mock_response)
    )

    result = client.chat.messages.count_tokens(
        model="claude-sonnet-4-20250514",
        messages=[{"role": "user", "content": "Hello"}],
    )
    assert result["input_tokens"] == 42


@respx.mock
@pytest.mark.parametrize("operation", ["create", "stream", "count_tokens"])
@pytest.mark.parametrize(
    "thinking",
    [
        {"type": "adaptive", "display": "updates"},
        {"type": "between_tools", "display": "future-display", "extension": {"enabled": True}},
        {"type": "enabled", "budget_tokens": 1},
    ],
)
def test_chat_configuration_passthrough(operation, thinking):
    path = "/v1/messages/count_tokens" if operation == "count_tokens" else "/v1/messages"
    route = respx.post(f"https://api.acedata.cloud{path}").mock(
        return_value=httpx.Response(200, json={})
        if operation != "stream"
        else httpx.Response(200, text="", headers={"content-type": "text/event-stream"})
    )
    body = {"model": "claude-sonnet-5-5", "messages": [], "thinking": thinking}
    if operation != "count_tokens":
        body.update(
            metadata={"user_id": "example-user-001"},
            output_config={
                "effort": "future-effort",
                "extension": True,
                "format": {"type": "json_schema", "schema": {"type": "object"}},
            },
            temperature=0.7,
        )
    with AceDataCloud(
        api_token="test-token",
        base_url="https://api.acedata.cloud",
        max_retries=0,
        headers={"anthropic-beta": "thinking-display-updates-2026-08-18"},
    ) as client:
        if operation == "count_tokens":
            client.chat.messages.count_tokens(**body)
        elif operation == "stream":
            list(client.chat.messages.create(**body, stream=True))
        else:
            client.chat.messages.create(**body)

    expected = dict(body)
    if operation != "count_tokens":
        expected["max_tokens"] = 4096
    if operation == "stream":
        expected["stream"] = True
    assert json.loads(route.calls.last.request.content) == expected
    assert route.calls.last.request.headers["anthropic-beta"] == "thinking-display-updates-2026-08-18"


@respx.mock
@pytest.mark.asyncio
@pytest.mark.parametrize("operation", ["create", "stream", "count_tokens"])
async def test_async_chat_configuration_passthrough(operation):
    path = "/v1/messages/count_tokens" if operation == "count_tokens" else "/v1/messages"
    route = respx.post(f"https://api.acedata.cloud{path}").mock(
        return_value=httpx.Response(200, json={})
        if operation != "stream"
        else httpx.Response(200, text="", headers={"content-type": "text/event-stream"})
    )
    body = {
        "model": "claude-sonnet-5-5",
        "messages": [],
        "thinking": {"type": "between_tools", "display": "updates", "extension": True},
    }
    if operation != "count_tokens":
        body["metadata"] = {"user_id": "example-user-001"}
        body["output_config"] = {
            "effort": "future-effort",
            "extension": True,
            "format": {"type": "json_schema", "schema": {"type": "object"}},
        }
    async with AsyncAceDataCloud(
        api_token="test-token",
        base_url="https://api.acedata.cloud",
        max_retries=0,
        headers={"anthropic-beta": "thinking-display-updates-2026-08-18"},
    ) as client:
        if operation == "count_tokens":
            await client.chat.messages.count_tokens(**body)
        elif operation == "stream":
            stream = await client.chat.messages.create(**body, stream=True)
            assert [chunk async for chunk in stream] == []
        else:
            await client.chat.messages.create(**body)

    expected = dict(body)
    if operation != "count_tokens":
        expected["max_tokens"] = 4096
    if operation == "stream":
        expected["stream"] = True
    assert json.loads(route.calls.last.request.content) == expected
    assert route.calls.last.request.headers["anthropic-beta"] == "thinking-display-updates-2026-08-18"


# ── Image Generation ──────────────────────────────────────────────────


@respx.mock
def test_images_generate(client):
    mock_response = {
        "success": True,
        "task_id": "task-abc",
        "data": [{"prompt": "A cat", "image_url": "https://cdn.acedata.cloud/cat.png"}],
    }
    respx.post("https://api.acedata.cloud/nano-banana/images").mock(
        return_value=httpx.Response(200, json=mock_response)
    )

    result = client.images.generate(prompt="A cat")
    assert result["data"][0]["image_url"] == "https://cdn.acedata.cloud/cat.png"


# ── Audio Generation ──────────────────────────────────────────────────


@respx.mock
def test_audio_generate(client):
    mock_response = {
        "success": True,
        "task_id": "task-audio",
        "data": [{"title": "My Song", "audio_url": "https://cdn.acedata.cloud/song.mp3"}],
    }
    respx.post("https://api.acedata.cloud/suno/audios").mock(return_value=httpx.Response(200, json=mock_response))

    result = client.audio.generate(prompt="A happy song")
    assert result["data"][0]["title"] == "My Song"


@respx.mock
def test_audio_generate_fish_uses_tts_endpoint(client):
    def _handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content.decode("utf-8"))
        assert payload["text"] == "Hello fish"
        assert "prompt" not in payload
        assert request.headers["model"] == "speech-1"
        return httpx.Response(200, json={"success": True, "task_id": "task-fish"})

    respx.post("https://api.acedata.cloud/fish/tts").mock(side_effect=_handler)

    result = client.audio.generate(prompt="Hello fish", provider="fish", model="speech-1")
    assert hasattr(result, "wait")


@respx.mock
@pytest.mark.parametrize("visibility", [None, "private"])
def test_fish_model_creation_accepts_201(client, visibility):
    response = {"_id": "d7900c21663f485ab63ebdb7e5905036", "visibility": "public"}
    route = respx.post("https://api.acedata.cloud/fish/model").mock(return_value=httpx.Response(201, json=response))
    params = {"title": "My Custom Voice", "voices": "https://example.com/sample-voice.mp3"}
    if visibility is not None:
        params["visibility"] = visibility

    assert client.fish.model(**params) == response
    assert json.loads(route.calls.last.request.content) == params


@respx.mock
@pytest.mark.asyncio
async def test_async_fish_model_creation_accepts_201(async_client):
    response = {"_id": "d7900c21663f485ab63ebdb7e5905036", "visibility": "public"}
    route = respx.post("https://api.acedata.cloud/fish/model").mock(return_value=httpx.Response(201, json=response))
    params = {"title": "My Custom Voice", "voices": "https://example.com/sample-voice.mp3"}

    async with async_client:
        assert await async_client.fish.model(**params) == response
    assert json.loads(route.calls.last.request.content) == params


@respx.mock
@pytest.mark.parametrize(("self_only", "has_more"), [(True, False), (True, True), (False, None)])
def test_audio_fish_model_endpoints(client, self_only, has_more):
    response = {"total": 0, "items": [], "has_more": has_more}
    route = respx.get("https://api.acedata.cloud/fish/model").mock(return_value=httpx.Response(200, json=response))
    respx.get("https://api.acedata.cloud/fish/model/model-1").mock(
        return_value=httpx.Response(200, json={"id": "model-1"})
    )

    model_list = client.audio.list_fish_models(page_size=10, page_number=2, self_only=self_only, sort_by="created_at")
    model_detail = client.audio.get_fish_model("model-1")

    assert model_list == response
    assert dict(route.calls.last.request.url.params) == {
        "page_size": "10",
        "page_number": "2",
        "self": str(self_only).lower(),
        "sort_by": "created_at",
    }
    assert model_detail["id"] == "model-1"


@respx.mock
@pytest.mark.asyncio
@pytest.mark.parametrize(("self_only", "has_more"), [(True, False), (False, None)])
async def test_async_audio_fish_model_pagination(async_client, self_only, has_more):
    response = {"total": 0, "items": [], "has_more": has_more}
    route = respx.get("https://api.acedata.cloud/fish/model").mock(return_value=httpx.Response(200, json=response))

    async with async_client:
        assert await async_client.audio.list_fish_models(self_only=self_only, sort_by="task_count") == response
    assert dict(route.calls.last.request.url.params) == {"self": str(self_only).lower(), "sort_by": "task_count"}


# ── Video Generation ──────────────────────────────────────────────────


@respx.mock
def test_video_generate(client):
    mock_response = {
        "success": True,
        "task_id": "task-video",
        "data": [{"video_url": "https://cdn.acedata.cloud/video.mp4"}],
    }
    respx.post("https://api.acedata.cloud/sora/videos").mock(return_value=httpx.Response(200, json=mock_response))

    result = client.video.generate(prompt="A sunset timelapse")
    assert result["data"][0]["video_url"] == "https://cdn.acedata.cloud/video.mp4"


# ── Search ────────────────────────────────────────────────────────────


@pytest.mark.parametrize("resolve_links", [None, False, True])
@respx.mock
def test_search_google(client, resolve_links):
    mock_response = {
        "organic": [{"title": "Example", "link": "https://example.com", "snippet": "An example", "position": 1}],
    }
    route = respx.post("https://api.acedata.cloud/serp/google").mock(
        return_value=httpx.Response(200, json=mock_response)
    )
    options = {} if resolve_links is None else {"resolve_links": resolve_links}
    result = client.search.google(query="example", country="US", page=2, number=10, **options)
    assert result == mock_response
    assert len(route.calls) == 1
    assert json.loads(route.calls[0].request.content) == {
        "query": "example",
        "type": "search",
        "country": "US",
        "page": 2,
        "number": 10,
        **options,
    }


# ── Tasks ─────────────────────────────────────────────────────────────


@respx.mock
def test_tasks_get(client):
    mock_response = {
        "id": "task-abc",
        "response": {"status": "succeeded", "data": [{"image_url": "https://cdn.acedata.cloud/ok.png"}]},
    }
    respx.post("https://api.acedata.cloud/nano-banana/tasks").mock(return_value=httpx.Response(200, json=mock_response))

    result = client.tasks.get("task-abc", service="nano-banana")
    assert result["response"]["status"] == "succeeded"


@respx.mock
def test_captcha_hcaptcha(client):
    respx.post("https://api.acedata.cloud/captcha/recognition/hcaptcha").mock(
        return_value=httpx.Response(200, json={"task_id": "captcha-1"})
    )
    respx.post("https://api.acedata.cloud/captcha/token/hcaptcha").mock(
        return_value=httpx.Response(200, json={"task_id": "captcha-2"})
    )
    respx.post("https://api.acedata.cloud/captcha/tasks").mock(
        return_value=httpx.Response(200, json={"task_id": "captcha-2", "status": "succeeded"})
    )

    recognition = client.captcha.recognition.hcaptcha(queries=["cat"], question="pick cat")
    token = client.captcha.token.hcaptcha(
        website_key="site-key",
        website_url="https://accounts.hcaptcha.com/demo",
    )
    task = client.captcha.tasks.retrieve(task_id="captcha-2")

    assert recognition["task_id"] == "captcha-1"
    assert token["task_id"] == "captcha-2"
    assert task["status"] == "succeeded"


# ── Platform Management ───────────────────────────────────────────────


@respx.mock
def test_platform_applications_list(client):
    mock = {"count": 1, "results": [{"id": "app-1", "service_id": "svc-1"}]}
    respx.get("https://platform.acedata.cloud/api/v1/applications/").mock(return_value=httpx.Response(200, json=mock))
    result = client.platform.applications.list()
    assert result["count"] == 1


@respx.mock
@pytest.mark.parametrize("allow_overdraft", [False, True])
def test_platform_applications_preserve_overdraft_state(client, allow_overdraft):
    application = {"allow_overdraft": allow_overdraft, "remaining_amount": -1, "used_amount": 2, "type": "Usage"}
    respx.get("https://platform.acedata.cloud/api/v1/applications/app-1/").respond(200, json=application)
    respx.get("https://platform.acedata.cloud/api/v1/applications/").respond(200, json={"results": [application]})
    creation = respx.post("https://platform.acedata.cloud/api/v1/applications/").respond(201, json=application)

    assert client.platform.applications.get("app-1") == application
    assert client.platform.applications.list()["results"] == [application]
    assert client.platform.applications.create(service_id="svc-1") == application
    assert json.loads(creation.calls.last.request.content) == {"service_id": "svc-1"}


@respx.mock
@pytest.mark.asyncio
@pytest.mark.parametrize("allow_overdraft", [False, True])
async def test_async_platform_applications_preserve_overdraft_state(async_client, allow_overdraft):
    application = {"allow_overdraft": allow_overdraft, "remaining_amount": -1, "used_amount": 2, "type": "Usage"}
    respx.get("https://platform.acedata.cloud/api/v1/applications/app-1/").respond(200, json=application)
    respx.get("https://platform.acedata.cloud/api/v1/applications/").respond(200, json={"results": [application]})
    creation = respx.post("https://platform.acedata.cloud/api/v1/applications/").respond(201, json=application)

    async with async_client:
        assert await async_client.platform.applications.get("app-1") == application
        assert (await async_client.platform.applications.list())["results"] == [application]
        assert await async_client.platform.applications.create(service_id="svc-1") == application
    assert json.loads(creation.calls.last.request.content) == {"service_id": "svc-1"}


@pytest.mark.parametrize("asynchronous", [False, True])
@respx.mock
@pytest.mark.asyncio
async def test_application_detail_preserves_exclusive_packages(client, async_client, asynchronous):
    detail = {"id": "app-1", "exclusive_packages": [{"id": "offer-1", "amount": 100, "price": 8, "final_price": 8}]}
    route = respx.get("https://platform.acedata.cloud/api/v1/applications/app-1/").respond(200, json=detail)

    if asynchronous:
        async with async_client:
            assert await async_client.platform.applications.get("app-1") == detail
    else:
        assert client.platform.applications.get("app-1") == detail

    assert route.call_count == 1


@respx.mock
def test_platform_credentials_list(client):
    mock = {"count": 1, "results": [{"id": "cred-1", "token": "platform-abc"}]}
    respx.get("https://platform.acedata.cloud/api/v1/credentials/").mock(return_value=httpx.Response(200, json=mock))
    result = client.platform.credentials.list()
    assert result["results"][0]["token"] == "platform-abc"


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    "restrictions",
    [
        {},
        {"allowed_ips": None},
        {"allowed_ips": []},
        {
            "allowed_ips": ["192.0.2.0/24", "2001:db8::1"],
        },
    ],
)
@respx.mock
@pytest.mark.asyncio
async def test_platform_credentials_create_preserves_ip_restrictions(client, async_client, asynchronous, restrictions):
    result = {"id": "cred-1", "allowed_ips": restrictions.get("allowed_ips") or None}
    route = respx.post("https://platform.acedata.cloud/api/v1/credentials/").respond(201, json=result)

    if asynchronous:
        async with async_client:
            created = await async_client.platform.credentials.create(application_id="app-1", **restrictions)
    else:
        created = client.platform.credentials.create(application_id="app-1", **restrictions)

    assert created == result
    assert route.call_count == 1
    assert json.loads(route.calls.last.request.content) == {"application_id": "app-1", **restrictions}


@respx.mock
def test_platform_credentials_rotate(client):
    mock = {"id": "cred-1", "token": "platform-new"}
    respx.post("https://platform.acedata.cloud/api/v1/credentials/cred-1/rotate/").mock(
        return_value=httpx.Response(200, json=mock)
    )
    result = client.platform.credentials.rotate("cred-1")
    assert result["token"] == "platform-new"


@pytest.mark.parametrize("asynchronous", [False, True])
@respx.mock
@pytest.mark.asyncio
async def test_scoped_account_token_routes(client, async_client, asynchronous):
    base = "https://platform.acedata.cloud/api/v1/platform-tokens"
    scopes = ["usage:read"]
    grants = {"scopes": ["orders:read", *scopes]}
    issued = {"id": "token-id", "token": "fixture-token", "scopes": scopes}
    subject = {"id": "user-id", "permissions": scopes}
    grantable = respx.get(f"{base}/scoped/").respond(200, json=grants)
    create = respx.post(f"{base}/scoped/").respond(201, json=issued)
    me = respx.get(f"{base}/me/").respond(200, json=subject)

    if asynchronous:
        async with async_client:
            tokens = async_client.platform.account_tokens
            assert await tokens.grantable_scopes() == grants
            assert await tokens.create_scoped(scopes=scopes) == issued
        async with AsyncAceDataCloud(api_token=issued["token"]) as scoped_client:
            assert await scoped_client.platform.account_tokens.me() == subject
    else:
        tokens = client.platform.account_tokens
        assert tokens.grantable_scopes() == grants
        assert tokens.create_scoped(scopes=scopes) == issued
        with AceDataCloud(api_token=issued["token"]) as scoped_client:
            assert scoped_client.platform.account_tokens.me() == subject

    assert (grantable.call_count, create.call_count, me.call_count) == (1, 1, 1)
    assert create.calls.last.request.headers["authorization"] == "Bearer test-token"
    assert json.loads(create.calls.last.request.content) == {"scopes": scopes}
    assert me.calls.last.request.headers["authorization"] == "Bearer fixture-token"


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("status", [403, 503])
@respx.mock
@pytest.mark.asyncio
async def test_scoped_account_token_creation_does_not_retry_or_fall_back(asynchronous, status):
    base = "https://platform.acedata.cloud/api/v1/platform-tokens"
    create = respx.post(f"{base}/scoped/").respond(status, json={"detail": "Fixture"})
    full = respx.post(f"{base}/").respond(201, json={})
    with pytest.raises(APIError) as exc:
        if asynchronous:
            async with AsyncAceDataCloud(api_token="test-token", max_retries=1) as sdk:
                await sdk.platform.account_tokens.create_scoped(scopes=["usage:read"])
        else:
            with AceDataCloud(api_token="test-token", max_retries=1) as sdk:
                sdk.platform.account_tokens.create_scoped(scopes=["usage:read"])
    assert exc.value.status_code == status
    assert create.call_count == 1
    assert not full.called


@respx.mock
def test_platform_models_list(client):
    mock = {"data": [{"id": "claude-sonnet-4-20250514", "owned_by": "anthropic"}]}
    respx.get("https://platform.acedata.cloud/api/v1/models/").mock(return_value=httpx.Response(200, json=mock))
    result = client.platform.models.list()
    assert result["data"][0]["id"] == "claude-sonnet-4-20250514"


@pytest.mark.parametrize("asynchronous", [False, True])
@respx.mock
@pytest.mark.asyncio
async def test_platform_documents_navigation(client, async_client, asynchronous):
    ids = ["00549e5b-5743-4561-89ae-0bce8ad3173b", "e50aac04-d8d2-427e-a350-e2af655199a5"]
    page = {"count": 2, "items": [{"id": ids[1], "parent_id": ids[0]}]}
    route = respx.get("https://platform.acedata.cloud/api/v1/documents/").respond(200, json=page)
    params = {"id": ids, "limit": 1, "offset": 1, "tag": "development", "lang": "en"}

    if asynchronous:
        async with async_client:
            result = await async_client.platform.documents.navigation(**params)
    else:
        result = client.platform.documents.navigation(**params)

    assert result == page
    assert route.call_count == 1
    query = route.calls.last.request.url.params
    assert query.get_list("id") == ids
    assert dict(query) == {
        "id": ids[0],
        "limit": "1",
        "offset": "1",
        "tag": "development",
        "lang": "en",
        "view": "navigation",
    }


@pytest.mark.parametrize("region", ["us", "cn", None])
@respx.mock
def test_platform_config_get(client, region):
    mock = {"features": {"DISCOUNT_FOR_X402": 0.9}, "region": region}
    route = respx.get("https://platform.acedata.cloud/api/v1/config/").mock(return_value=httpx.Response(200, json=mock))
    assert client.platform.config.get() == mock
    assert route.call_count == 1
    assert not route.calls.last.request.url.query


@pytest.mark.parametrize("region", ["us", "cn", None])
@respx.mock
@pytest.mark.asyncio
async def test_async_platform_config_get(async_client, region):
    mock = {"features": {}, "region": region}
    route = respx.get("https://platform.acedata.cloud/api/v1/config/").mock(return_value=httpx.Response(200, json=mock))
    try:
        assert await async_client.platform.config.get() == mock
        assert route.call_count == 1
        assert not route.calls.last.request.url.query
    finally:
        await async_client.close()


# ── Error Mapping ─────────────────────────────────────────────────────


@respx.mock
def test_auth_error(client):
    respx.post("https://api.acedata.cloud/openai/chat/completions").mock(
        return_value=httpx.Response(
            401, json={"error": {"code": "invalid_token", "message": "Bad token"}, "trace_id": "t-1"}
        )
    )
    with pytest.raises(AuthenticationError) as exc_info:
        client.openai.chat.completions.create(model="test", messages=[{"role": "user", "content": "hi"}])
    assert exc_info.value.status_code == 401
    assert exc_info.value.trace_id == "t-1"


@respx.mock
def test_balance_error(client):
    respx.post("https://api.acedata.cloud/openai/chat/completions").mock(
        return_value=httpx.Response(
            403, json={"error": {"code": "used_up", "message": "Balance insufficient"}, "trace_id": "t-2"}
        )
    )
    with pytest.raises(InsufficientBalanceError):
        client.openai.chat.completions.create(model="test", messages=[{"role": "user", "content": "hi"}])


@respx.mock
def test_rate_limit_error(client):
    respx.post("https://api.acedata.cloud/openai/chat/completions").mock(
        return_value=httpx.Response(
            429, json={"error": {"code": "too_many_requests", "message": "Slow down"}, "trace_id": "t-3"}
        )
    )
    with pytest.raises(RateLimitError):
        client.openai.chat.completions.create(model="test", messages=[{"role": "user", "content": "hi"}])


@respx.mock
def test_validation_error(client):
    respx.post("https://api.acedata.cloud/openai/chat/completions").mock(
        return_value=httpx.Response(
            400, json={"error": {"code": "bad_request", "message": "Invalid model"}, "trace_id": "t-4"}
        )
    )
    with pytest.raises(ValidationError):
        client.openai.chat.completions.create(model="bad", messages=[{"role": "user", "content": "hi"}])


# ── Async Tests ───────────────────────────────────────────────────────


@respx.mock
@pytest.mark.asyncio
async def test_async_openai_completions(async_client):
    mock_response = {
        "id": "chatcmpl-async",
        "choices": [{"index": 0, "message": {"role": "assistant", "content": "Async!"}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 5, "completion_tokens": 3, "total_tokens": 8},
    }
    respx.post("https://api.acedata.cloud/openai/chat/completions").mock(
        return_value=httpx.Response(200, json=mock_response)
    )

    result = await async_client.openai.chat.completions.create(
        model="claude-sonnet-4-20250514",
        messages=[{"role": "user", "content": "Hi"}],
    )
    assert result["choices"][0]["message"]["content"] == "Async!"
    await async_client.close()


@pytest.mark.parametrize("resolve_links", [None, False, True])
@respx.mock
@pytest.mark.asyncio
async def test_async_search(async_client, resolve_links):
    mock_response = {"organic": [{"title": "Async Example", "link": "https://example.com"}]}
    route = respx.post("https://api.acedata.cloud/serp/google").mock(
        return_value=httpx.Response(200, json=mock_response)
    )
    options = {} if resolve_links is None else {"resolve_links": resolve_links}
    async with async_client:
        result = await async_client.search.google(query="async test", language="en", range="w", **options)
    assert result == mock_response
    assert len(route.calls) == 1
    assert json.loads(route.calls[0].request.content) == {
        "query": "async test",
        "type": "search",
        "language": "en",
        "range": "w",
        **options,
    }


@respx.mock
@pytest.mark.asyncio
async def test_async_images(async_client):
    mock_response = {
        "success": True,
        "task_id": "task-async",
        "data": [{"image_url": "https://cdn.acedata.cloud/async.png"}],
    }
    respx.post("https://api.acedata.cloud/nano-banana/images").mock(
        return_value=httpx.Response(200, json=mock_response)
    )

    result = await async_client.images.generate(prompt="Test async")
    assert result["data"][0]["image_url"] == "https://cdn.acedata.cloud/async.png"
    await async_client.close()


# ── No Token Error ────────────────────────────────────────────────────


def test_no_token_error(monkeypatch):
    monkeypatch.delenv("ACEDATACLOUD_API_TOKEN", raising=False)
    with pytest.raises(AuthenticationError, match="api_token is required"):
        AceDataCloud()


@pytest.mark.parametrize("operation", ["generate", "edit"])
@respx.mock
def test_openai_gif_parameters(client, operation):
    path = "generations" if operation == "generate" else "edits"
    route = respx.post(f"https://api.acedata.cloud/openai/images/{path}").mock(
        return_value=httpx.Response(200, json={"task_id": "gif-task"})
    )
    args = {
        "model": "gpt-image-2.6-flare",
        "prompt": "animate",
        "output_format": "gif",
        "frame_count": 9,
        "frame_duration_ms": 200,
    }
    if operation == "edit":
        args["image"] = "https://example.com/reference.png"
    getattr(client.openai.images, operation)(**args)
    assert json.loads(route.calls.last.request.content) == args


@pytest.mark.parametrize("async_mode", [False, True])
async def test_openai_multipart_edit_uploads_images_and_mask(client, async_client, async_mode):
    with respx.mock:
        route = respx.post("https://api.acedata.cloud/openai/images/edits").mock(
            return_value=httpx.Response(200, json={"task_id": "existing-fixture-id"})
        )
        opts = {
            "images": [("first.png", b"first"), ("second.png", b"second")],
            "mask": ("mask.png", b"mask"),
            "prompt": "Add a hat",
            "model": "gpt-image-2.6-flare",
            "n": 2,
            "async_": True,
        }
        if async_mode:
            result = await async_client.openai.images.edit_multipart(**opts)
        else:
            result = client.openai.images.edit_multipart(**opts)
        assert result["task_id"] == "existing-fixture-id"
        assert route.call_count == 1
        request = route.calls.last.request
        assert request.headers["authorization"] == "Bearer test-token"
        content_type = request.headers["content-type"]
        assert content_type.startswith("multipart/form-data; boundary=")
        mime = BytesParser(policy=policy.default).parsebytes(
            f"Content-Type: {content_type}\r\n\r\n".encode() + request.content
        )
        assert [
            (part.get_param("name", header="Content-Disposition"), part.get_filename(), part.get_payload(decode=True))
            for part in mime.iter_parts()
        ] == [
            ("prompt", None, b"Add a hat"),
            ("model", None, b"gpt-image-2.6-flare"),
            ("n", None, b"2"),
            ("async", None, b"true"),
            ("image", "first.png", b"first"),
            ("image", "second.png", b"second"),
            ("mask", "mask.png", b"mask"),
        ]


@pytest.mark.parametrize("operation", ["generate", "edit"])
@respx.mock
@pytest.mark.asyncio
async def test_async_openai_gif_parameters(async_client, operation):
    path = "generations" if operation == "generate" else "edits"
    route = respx.post(f"https://api.acedata.cloud/openai/images/{path}").mock(
        return_value=httpx.Response(200, json={"task_id": "gif-task"})
    )
    args = {
        "model": "gpt-image-2.6-sunburst:official",
        "prompt": "animate",
        "output_format": "gif",
        "frame_count": 9,
        "frame_duration_ms": 200,
    }
    if operation == "edit":
        args["image"] = "https://example.com/reference.png"
    try:
        await getattr(async_client.openai.images, operation)(**args)
    finally:
        await async_client.close()
    assert json.loads(route.calls.last.request.content) == args


@pytest.mark.parametrize("async_mode", [False, True])
@respx.mock
@pytest.mark.asyncio
async def test_openai_markup_and_complexity_payload(client, async_client, async_mode):
    route = respx.post("https://api.acedata.cloud/openai/images/edits").mock(
        return_value=httpx.Response(200, json={"task_id": "same-id"})
    )
    args = {
        "image": "https://example.test/base.png",
        "prompt": "edit",
        "model": "gpt-image-2.6-flare",
        "complexity": "low",
        "markup": {"image_url": "https://example.test/markup.png"},
    }
    if async_mode:
        await async_client.openai.images.edit(**args)
        await async_client.close()
    else:
        client.openai.images.edit(**args)
    assert json.loads(route.calls.last.request.content) == args


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("collection", ["items", "results"])
@respx.mock
@pytest.mark.asyncio
async def test_credential_metadata_keeps_only_ids_and_hints(client, async_client, collection, asynchronous):
    raw = {
        "count": 7,
        collection: [
            {
                "id": "old",
                "token": "private",
                "token_part": "private",
                "application": {"credentials": [{"password": "private"}]},
            },
            {"id": "new", "token": None, "token_once": True, "token_part": "ab****cd"},
        ],
    }
    route = respx.get("https://platform.acedata.cloud/api/v1/credentials/").respond(200, json=raw)
    if asynchronous:
        async with async_client:
            page = await async_client.platform.credentials.list_metadata(application_id="app", offset=5)
    else:
        page = client.platform.credentials.list_metadata(application_id="app", offset=5)
    assert page == {
        "count": 7,
        "items": [
            {"id": "old", "token_once": False, "token_part": None},
            {"id": "new", "token_once": True, "token_part": "ab****cd"},
        ],
    }
    assert dict(route.calls.last.request.url.params) == {
        "application_id": "app",
        "offset": "5",
        "credential_metadata_only": "1",
    }


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("operation", ["create", "rotate"])
@respx.mock
@pytest.mark.asyncio
async def test_one_time_issue_preserves_only_response_and_disables_replay(asynchronous, operation):
    path = "/api/v1/credentials/" + ("cred/rotate/" if operation == "rotate" else "")
    args = {"credential_id": "cred"} if operation == "rotate" else {"application_id": "app"}
    issued = {"id": "cred", "token_once": True, "token": "private"}
    route = respx.post("https://platform.acedata.cloud" + path).respond(201, json=issued)
    if asynchronous:
        async with AsyncAceDataCloud(api_token="test-token", max_retries=1) as sdk:
            call = getattr(sdk.platform.credentials, operation)
            assert await call(**args, retry=False) == issued
            route.respond(503, json={})
            with pytest.raises(APIError):
                await call(**args, retry=False)
    else:
        with AceDataCloud(api_token="test-token", max_retries=1) as sdk:
            call = getattr(sdk.platform.credentials, operation)
            assert call(**args, retry=False) == issued
            route.respond(503, json={})
            with pytest.raises(APIError):
                call(**args, retry=False)
    assert route.call_count == 2
    assert b"retry" not in route.calls.last.request.content
