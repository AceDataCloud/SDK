<!-- Generated from README.md by AceDataCloud/Index plans/plugin-readme-audit/render_channel_readmes.py. -->

# AceDataCloud SDK

Official SDK clients for the [AceDataCloud API](https://platform.acedata.cloud?utm_source=github&utm_medium=referral&utm_campaign=evergreen).

## Quickstart

[Get an application API key](#get-your-ace-data-cloud-api-key), then send your first chat request with
[Python](../python/README.md#quick-start), [TypeScript](../typescript/README.md#quick-start), or [Go](../go/README.md#quick-start).

## Get your Ace Data Cloud API key

1. Open [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications?utm_source=github&utm_medium=referral&utm_campaign=evergreen). Sign in, or register an account first.
2. Open **General Application**. Use your saved application key or choose **Manage Keys → Create**. Protected keys are shown only once. Save the raw value privately when issued. A masked preview cannot authenticate requests. Pass the raw value to the SDK, without a `Bearer ` prefix. Check that the key allows the service and that your balance covers the [current price](https://platform.acedata.cloud/models?utm_source=github&utm_medium=referral&utm_campaign=evergreen). A `platform-...` account token cannot replace a generation key.

![Copy the General application API key](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

See the [detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) for permissions, limits and expiration.

Save the key in the client's credential store or the environment variable shown below. Never put it in a prompt, shared workflow, screenshot, or Git commit. If authentication fails, check the full copied value, application/service access, expiration, usage limit, and balance before creating another key.

Use this application key for API requests. SDK account-management methods require the separate credential described in their management documentation; do not interchange it with the API key. The optional x402 payment flow below is a separate way to pay for supported requests.

## Optional project keys

If the **General Application** card does not have a key yet, select **Create API Key**.
For independently revocable credentials, use **Keys / Manage Keys → Create** and
review allowed APIs, limits, expiration and any IP allowlist in the
[detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen).
Task lookup permission does not grant permission to submit generation.

To create a project key programmatically, use an **Account Token** with the
existing Python or TypeScript `client.platform.credentials.create` method.
Pass `allowed_ips` with up to 100 IPv4 or IPv6 addresses or CIDR ranges
(for example, `192.0.2.0/24`). Omit it or pass `null` (`None` in Python) or `[]`
for no IP restriction. The Platform checks the caller's source IP for both
billable requests and task lookups; a missing or non-matching IP returns HTTP 403.

### Handle protected credentials in account tools

Use an account client with the required credential permissions. For inventory, call
`client.platform.credentials.list_metadata(application_id=app_id)` in Python
or `await client.platform.credentials.listMetadata({ application_id: appId })`
in TypeScript. Each returns `count` and `items` with only `id`, `token_once`
and the optional masked hint `token_part`. These methods also filter old server
responses. Existing `list` methods preserve the raw server response, which may
contain secrets or `token: null`. Never print these responses.

Use `create(application_id=app_id, retry=False)` or
`rotate(credential_id, retry=False)` in Python. The TypeScript equivalents are
`create({ applicationId, retry: false })` and `rotate(credentialId, { retry: false })`.
The flag controls local retries and leaves the server policy unchanged. Store
the returned token immediately in a private secret store. If the response is
lost, check the credential IDs before taking further action. Rotation invalidates
the old key. For gradual replacement, create a new key, switch clients, verify
them, then revoke the previous key.

## For single-service integration maintainers

The public SDK is shared infrastructure for independently named service integrations. Keep the service identity visible (for example **Suno by Ace Data Cloud**) and point users to that platform's verified install entry, not only to a generic API URL. The SDK itself is not a default provider listing in another application.

Use the [English/Chinese first-use templates and real API-key screenshot sources](../docs/integration-onboarding/README.md) to build the service's installation → application key → host credential → first request → same-task retrieval guide. The templates preserve the current three UTM fields and require platform-specific instructions; they do not generate fake screenshots or claim a marketplace release.

## Languages

**LlamaIndex example:** [web search → extraction → cited retrieval](../python/examples/llamaindex/README.md)
([中文](../python/examples/llamaindex/README.zh-CN.md)), with a no-token offline demo and hosted MCP discovery.

| Language | Directory | Package |
|----------|-----------|---------|
| Python | [python](../python/) | `acedatacloud` |
| TypeScript | [typescript](../typescript/) | `@acedatacloud/sdk` |
| Go | [go](../go/) | `github.com/AceDataCloud/SDK/go` |

## Claude Fable 5.2

Unified chat entrypoints use the public `/v1` protocols and accept explicit model IDs across providers:

| Protocol | Python / TypeScript | Go |
| --- | --- | --- |
| Chat Completions | `client.chat.completions.create(...)` | `client.Chat().Completions().Create(...)` |
| Responses | `client.responses.create(...)` | `client.Responses().Create(...)` |
| Messages | `client.chat.messages.create(...)` | `client.Chat().Messages().Create(...)` |

Use the protocol published for the selected model. For example, `claude-sonnet-5-5` supports both Chat Completions and Messages. These methods preserve the model ID; they do not substitute another model or fall back to a different protocol. Per-API enum counts are not the complete cross-protocol catalog. Existing `client.openai` methods retain their current routes.

The [Responses request schema](https://platform.acedata.cloud/documents/openai-responses?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
no longer lists `background`. Omit it; use the JSON response or `stream: true` for SSE.

`claude-opus-5-6`, `claude-sonnet-5-6`, `gemini-helium`,
`deepseek-v4.1-flash-1214`, and `MiniMax-M4` support text requests and streaming
on all three unified protocols. The Platform may fulfill a compatibility ID
with a different model, but the response's `model` retains the requested ID.
See [current models and pricing](https://platform.acedata.cloud/models?utm_source=github&utm_medium=referral&utm_campaign=evergreen).

Native Messages examples for `claude-fable-5-2`: [Python](../python/README.md#claude-fable-52), [TypeScript](../typescript/README.md#claude-fable-52), and [Go](../go/README.md#claude-fable-52). All three SDKs accept the exact model ID without a new client release.

## GLM and Localization models

`glm-5.4`, `glm-5.3-flash`, and `glm-5.3-flashx` are public model IDs for the
existing GLM and AI Chat clients. The unified Chat Completions, Responses and
Messages clients also preserve these IDs without selecting a fallback; Go uses
these unified clients. See the [GLM guide](https://platform.acedata.cloud/documents/glm-chat-completions?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
and [current pricing](https://platform.acedata.cloud/services/glm?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

Localization's existing `translate` / `Translate` method now accepts
`gpt-4o-mini` as its model, also used when omitted. `gpt-3.5` and `gpt-4` are no
longer offered for translation. See the
[Localization guide](https://platform.acedata.cloud/documents/localization-translation-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
and [current pricing](https://platform.acedata.cloud/services/localization?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

OpenAI image generation and editing require an explicit current model selection
in SDK examples, such as `gpt-image-2`; the retired DALL·E and GPT Image 1 / 1.5
models are no longer offered, and edits no longer have a retired model default.
Public `:reverse`, `:official`, `:free` and legacy chat aliases remain unchanged
where listed by their API. Use a [General application API key](#get-your-ace-data-cloud-api-key)
with the required service access; see the
[detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

## MAGI-2 video

MAGI-2 turns text, frames, or reference media into a 4–30 second 1080p MP4, with optional audio.

### MAGI Quickstart

[Copy your General Application API key](#get-your-ace-data-cloud-api-key) and export it as `ACEDATACLOUD_API_TOKEN`. For requests paid from your application balance, MAGI reserves 6 Credits at submission. A four-second clip still costs 3.52 Credits at list price, and task lookup is free. Submit once (requires `curl` and `jq`):

```bash
receipt=$(curl --fail-with-body --silent --show-error https://api.acedata.cloud/magi/videos \
  -H "Authorization: Bearer $ACEDATACLOUD_API_TOKEN" \
  --json '{"model":"magi-2","prompt":"A blue paper boat bobs on gentle ripples in a sunlit pond. Static camera. Soft water sounds.","duration":4,"ratio":"16:9","resolution":"1080p","generate_audio":true,"async":true}')
```

```json
{
  "task_id": "87ca118a-8e70-47d5-afc8-dd32bb22d7b0",
  "trace_id": "fac42a3a-492c-493e-a36b-5b5fe59d0544"
}
```

Use the returned task ID, not the sample ID. Rerun only the query below while `response` is absent. If the record is empty, check the ID and key rather than polling indefinitely.

```bash
TASK_ID=$(jq -er .task_id <<< "$receipt")
record=$(curl --fail-with-body --silent --show-error https://api.acedata.cloud/magi/tasks \
  -H "Authorization: Bearer $ACEDATACLOUD_API_TOKEN" \
  --json "$(jq -nc --arg id "$TASK_ID" '{action:"retrieve",id:$id}')")
jq . <<< "$record"
```

Pending response (a separate recorded task illustrating the pending shape):

```json
{
  "id": "36307c58-8099-4827-a8ef-9851f7c63841",
  "trace_id": "dd0206d3-55d5-4378-a870-b77d2056c502",
  "created_at": 1797345723.8819134
}
```

Completed response for the original paper boat submission (timestamps omitted as in the API example):

```json
{
  "id": "87ca118a-8e70-47d5-afc8-dd32bb22d7b0",
  "trace_id": "fac42a3a-492c-493e-a36b-5b5fe59d0544",
  "response": {
    "success": true,
    "task_id": "87ca118a-8e70-47d5-afc8-dd32bb22d7b0",
    "trace_id": "fac42a3a-492c-493e-a36b-5b5fe59d0544",
    "data": {
      "model": "magi-2",
      "duration": 4,
      "resolution": "1080p",
      "ratio": "16:9",
      "video_url": "https://cdn.acedata.cloud/uploads/magi-2-8511623e626a.mp4"
    },
    "cost": {"list_amount": 3.52, "amount": 3.168, "currency": "credit"}
  }
}
```

When `response.success` is `true`, download `response.data.video_url` before your link expires. On failure, read `response.error` instead.

### MAGI SDK and task options

Submit with `client.magi.generate(...)` in Python or TypeScript, or `client.Magi().Generate(...)` in Go. Save the handle ID before waiting. To resume later, use `magi.tasks(...)` / `Magi().Tasks(...)` with the original ID. Batch queries use `action="retrieve_batch"` and accept 1–100 IDs in input order. Trace-ID queries require the original account and application.

[MAGI generation guide](https://platform.acedata.cloud/documents/magi-videos-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Task guide](https://platform.acedata.cloud/documents/magi-tasks-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Current pricing](https://platform.acedata.cloud/services/magi?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Wan video models

The Wan provider accepts `wan2.7-t2v` with a `prompt`, `wan2.7-i2v` with a `first_frame` or `first_clip` in `media`, `wan2.7-r2v` and `wan2.6-r2v-flash` with `prompt` and reference media, and `wan2.7-videoedit` with a `video` in `media`. Existing Wan and HappyWan model IDs are unchanged. Each media item uses `type` and `url`; Wan 2.7 reference images or videos can also carry `reference_voice`.

For video editing, use `audio_setting="origin"` in Python, `audioSetting: 'origin'` in TypeScript, or `AudioSetting: "origin"` in Go to keep the source audio. Omit duration to keep the source length, or send `0` explicitly (in Go, `Extra: map[string]any{"duration": 0}`). Save the task handle and poll the original ID; the newer models return the finished MP4 in `response.data.video_url`.

[Wan video guide](https://platform.acedata.cloud/documents/wan-videos?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Current pricing](https://platform.acedata.cloud/services/wan?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Grok Imagine video

Grok Imagine generates video from a text prompt or an input image.

### Grok Video Quickstart

[Copy your General Application API key](#get-your-ace-data-cloud-api-key) and set `ACEDATACLOUD_API_TOKEN` to the copied value. With the [Python SDK](../python/README.md#installation) installed, submit a six-second text-to-video request:

```python
import json

from acedatacloud import AceDataCloud

with AceDataCloud(base_url="https://api.acedata.cloud") as client:
    result = client.video.generate(
        provider="grok",
        model="grok-imagine-video-1.5-fast:reverse",
        prompt="A cinematic shot of a kitten chasing a butterfly in a sunlit garden",
        resolution="480p",
        duration=6,
    )
    print(json.dumps(result, indent=2))
```

```json
{
  "success": true,
  "task_id": "b8976e18-32dc-4718-9ed8-1ea090fcb6ea",
  "trace_id": "fb751e1e-4705-49ea-9fd4-5024b7865ea2",
  "data": [
    {
      "id": "grok-imagine-video-1.5-fast:reverse:41eb9a5f-3b2d-4d1e-9f5a-6c2f1a0b9e77",
      "video_url": "https://cdn.acedata.cloud/c8cbf53aa0.mp4",
      "state": "succeeded"
    }
  ]
}
```

When the result succeeds, open or download `data[0].video_url`.

### Grok Video pricing

`grok-imagine-video-1.5-fast:reverse` costs 0.77 Credits per 6–10-second video,
1.97 Credits per 11–20-second video, or 3.06 Credits per 21–30-second video,
regardless of resolution. `grok-imagine-video:reverse` costs 0.126 Credits per
output second.

[Grok Video integration guide](https://platform.acedata.cloud/documents/grok-videos-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Current pricing](https://platform.acedata.cloud/services/grok?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Seedance audio and cost estimates

The Seedance provider omits `generate_audio` when unspecified so the server can
apply the selected model's default. Seedance 1.5 Pro defaults to audio; pass
`generate_audio=False` in Python, `generateAudio: false` in TypeScript, or a pointer
to `false` in Go's `SeedanceGenerateRequest.GenerateAudio` for silent video.
The Go field is now `*bool`: replace explicit boolean values with pointers; `nil`
leaves the choice to the server. Seedance 2.0 and 2.5 also accept this parameter.

When resolution is omitted, estimates use 1080p for 1.0 Pro / Pro Fast and 720p
for 1.0 Lite / 1.5 Pro. For 1.0, `frames` takes precedence over `duration` and is
estimated as `frames / 24` seconds. For 2.x, only video references use the
video-reference pricing tier; image and audio references use the ordinary tier.
See the [Seedance guide](https://platform.acedata.cloud/documents/seedance-videos?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
and [current pricing](https://platform.acedata.cloud/services/seedance?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

## Seedream output and reference-image billing

Seedream 5.5 charges 0.226 Credits per successful output at no more than
2,610,000 pixels, or 0.400 Credits at supported higher pixel tiers, plus
0.087 Credits per input reference image. Seedream 5.0 Flash charges 0.209 Credits
per successful output; reference images are free. Layer decomposition is billed
by successful output count, including the base image.

Seedream 5.0 Pro's first reference image is free; each additional reference costs
0.035 Credits. Ordinary output costs 0.53 Credits per successful image at no more
than 2,610,000 pixels, or 1.06 Credits above that threshold, with layer outputs at
half the corresponding rate (0.265 / 0.53 Credits). One low-tier output with 1, 2
or 7 references costs 0.53, 0.565 or 0.74 Credits respectively.

Lite, 4.5 and 4.0 sequential-image estimates use the requested maximum output
count, with at most 15 input and output images combined. Pro layer decomposition
estimates allow up to 17 outputs including the base image. Final settlement uses
successful outputs and their pixel tiers; applicable reference-image charges are
counted only once. The SDK returns usage unchanged, not a local price estimate.
See the [Seedream guide](https://platform.acedata.cloud/documents/seedream-images?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
and [current pricing](https://platform.acedata.cloud/services/seedream?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

## Google SERP destination links

Google SERP can resolve Google redirects in result `link` fields to destination
web addresses. Set `resolve_links=True` in Python (sync or async),
`resolveLinks: true` in TypeScript, or `SearchRequest.ResolveLinks` to a pointer
to `true` in Go. The option is omitted when unspecified; the server defaults to
`false`. Explicit `false` is preserved, and existing extra-field parameters remain
supported.

Resolution runs in parallel with a maximum wait of 2 seconds per page. Unresolved
or timed-out entries retain their original links; the SDK returns the response
unchanged and does not resolve links locally. See the
[Google SERP guide](https://platform.acedata.cloud/documents/serp-google?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
and [current pricing](https://platform.acedata.cloud/services/serp?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

## Gemini native GenerateContent

The native Gemini API generates text or images using `contents` and a model ID
in the URL. It uses a different request and response format from Chat Completions.

### Gemini Quickstart

[Copy your General Application API key](#get-your-ace-data-cloud-api-key) and set
`ACEDATACLOUD_API_TOKEN` to the copied value. Send a text request:

```bash
curl --fail-with-body --silent --show-error \
  'https://api.acedata.cloud/v1/models/gemini-3.1-flash-lite:generateContent' \
  -H "Authorization: Bearer $ACEDATACLOUD_API_TOKEN" \
  --json '{"contents":[{"role":"user","parts":[{"text":"Reply with exactly: Hello!"}]}],"generationConfig":{"maxOutputTokens":128}}'
```

```json
{
  "candidates": [
    {"content": {"role": "model", "parts": [{"text": "Hello!"}]}, "finishReason": "STOP"}
  ],
  "modelVersion": "gemini-3.1-flash-lite",
  "model": "gemini-3.1-flash-lite"
}
```

This excerpt is from the Backend OpenAPI example; usage fields are omitted.
Read the reply from `candidates[0].content.parts[0].text`.

[Gemini API reference](https://platform.acedata.cloud/documents/gemini-generate-content-api?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Current pricing](https://platform.acedata.cloud/services/gemini?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

### Native Gemini image generation and editing

For images, use the Gemini model ID below, not the alias used in the body of
`/nano-banana/images`. These models support non-streaming `generateContent` on
`/v1` and `/v1beta`; use `/v1` for new calls. Only the original Nano Banana,
Nano Banana 2 and Nano Banana Pro also support `streamGenerateContent?alt=sse`.

| Model | Native Gemini model ID | `generationConfig.imageConfig.imageSize` |
| --- | --- | --- |
| Nano Banana | `gemini-2.5-flash-image` | `1K` |
| Nano Banana 2 | `gemini-3.1-flash-image` | `512px` (`512` or `0.5K` also accepted), `1K`, `2K`, `4K` |
| Nano Banana Pro | `gemini-3-pro-image` | `1K`, `2K`, `4K` |
| Nano Banana 2 Lite | `gemini-3.1-flash-lite-image` | `1K` (`1024px` also accepted) |
| Nano Banana 2.1 | `gemini-nano-banana-2.1` | `1K`, `2K`, `4K` |
| Nano Banana 3 | `gemini-nano-banana-3` | `1K`, `2K`, `4K`, `8K` |

To generate an image, send a text prompt in `contents[].parts`. For an edit,
add `inlineData` with `mimeType` and base64 `data` to the same message. For
example, with the Python SDK installed:

```python
import base64
from pathlib import Path

from acedatacloud import AceDataCloud

with AceDataCloud(base_url="https://api.acedata.cloud") as client:
    result = client.gemini.generate_content(
        model="gemini-nano-banana-3",
        contents=[{"role": "user", "parts": [{"text": "A blue ceramic mug on a white background."}]}],
        generationConfig={"responseModalities": ["IMAGE"], "imageConfig": {"imageSize": "1K", "aspectRatio": "1:1"}},
    )

parts = [
    part
    for candidate in result.get("candidates") or []
    for part in candidate.get("content", {}).get("parts", [])
    if not part.get("thought") and part.get("inlineData", {}).get("mimeType", "").startswith("image/")
]
if not parts:
    raise SystemExit("No image returned; check the response's finish reason or prompt feedback.")

for index, part in enumerate(parts):
    image = part["inlineData"]
    extension = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(image["mimeType"], "img")
    Path(f"mug-{index}.{extension}").write_bytes(base64.b64decode(image["data"]))
```

The default size is `1K`. When you set `responseModalities` explicitly, include
`IMAGE`. The API accepts one candidate (`candidateCount: 1`). A successful
image result is billed once at the selected model and size, even if it has
multiple image parts for layers. Text-only results do not incur an image charge.
For multi-turn editing, keep the original part order and `thoughtSignature`.

### Gemini SDK methods

Set the client base URL to `https://api.acedata.cloud`. Pass the model ID and
native `contents`; additional fields use the Gemini JSON shape (for example,
`generationConfig`). Streaming methods keep native response objects, including
usage frames whose `candidates` can be `null`.

| Language | Client base option | JSON | SSE |
| --- | --- | --- | --- |
| Python | `base_url` | `client.gemini.generate_content(...)` | `client.gemini.stream_generate_content(...)` |
| TypeScript | `baseURL` | `client.gemini.generateContent(...)` | `client.gemini.streamGenerateContent(...)` |
| Go | `WithBaseURL` | `client.Gemini().GenerateContent(...)` | `client.Gemini().StreamGenerateContent(...)` |

## Veo 3.1 Lite

New generation requests should explicitly set `model="veo31-lite"` in Python,
`model: 'veo31-lite'` in TypeScript, or `Model: VeoModel31Lite` in Go, together
with `action="text2video"` and `prompt` (or image inputs for image generation).
Veo generates 8-second videos at `720p` (default) or `1080p`, not 4K or GIF.
Legacy model IDs remain accepted: the server generates with Veo 3.1 Lite but
retains each requested ID's original pricing. SDK clients preserve the supplied
ID and leave omitted resolution to the server.
See the [Veo guide](https://platform.acedata.cloud/documents/veo-videos?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
and [current pricing](https://platform.acedata.cloud/services/veo?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

## Omni 1.2 Flash videos

The existing `video` modality client accepts `provider="gemini"` in Python,
`provider: 'gemini'` in TypeScript, or `VideoGenerateRequest.Provider: "gemini"`
in Go. Explicitly select `model="omni-1.2-flash"` and supply `prompt`; the route
is `/gemini/videos`, separate from native Gemini GenerateContent.

Pass native snake_case video fields through Python keyword arguments,
TypeScript options, or Go's `Extra` map. `resolution` accepts `360p`, `720p`
(default), `1080p`, or `4K`. Text, first-frame and reference generation use
`duration` of 3–15 seconds (default 10); `generation_type="frame"` uses one
`image_urls` entry, and `reference` accepts 1–10. Editing uses `edit` and one
`video_urls` entry without images or duration. Extension uses `extend`, one video
without images, and 3–10 seconds of new output.

For asynchronous submission, set `async_=True`, `async: true`, or `Async: true`.
Query the returned handle's original ID through `/gemini/tasks` until complete,
then read `response.data[].video_url` or the handle's `urls()` / `URLs()`.
`omni-flash` remains the server default; it retains its own input restrictions.
See the [Gemini video guide](https://platform.acedata.cloud/documents/gemini-videos?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
and [current pricing](https://platform.acedata.cloud/services/gemini?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

## MiniMax M4 chat

Use the existing unified Chat Completions client with the exact model ID
`MiniMax-M4` and an application API key authorized for MiniMax. Set the calling
base URL to `https://api.acedata.cloud`; these methods send `/v1/chat/completions`,
the public alias of `/minimax/chat/completions`.

| Language | Method | Required input | Output budget |
| --- | --- | --- | --- |
| Python | `client.chat.completions.create(...)` | `model="MiniMax-M4"`, `messages=[{"role": "user", "content": "Reply with just the word OK."}]` | `max_completion_tokens=120` |
| TypeScript | `client.chat.completions.create(...)` | `model: 'MiniMax-M4'`, `messages: [{role: 'user', content: 'Reply with just the word OK.'}]` | `max_completion_tokens: 120` |
| Go | `client.Chat().Completions().Create(...)` | `ChatCompletionRequest{Model: "MiniMax-M4", Messages: []map[string]any{{"role": "user", "content": "Reply with just the word OK."}}}` | `Extra: map[string]any{"max_completion_tokens": 120}` |

Read ordinary text from `choices[0].message.content`. Streaming uses `stream=True`
in Python, `stream: true` in TypeScript, or `CreateStream` in Go; request
`stream_options.include_usage=true` (inside `Extra` in Go) and read text from
`choices[].delta.content`, then the final `usage` frame. Input tokens include
`prompt_tokens_details.cached_tokens`; output tokens already include reasoning.
Keep assistant/tool messages intact for tool continuations. MiniMax M4 is also
available for text requests and streaming via `/v1/responses` and `/v1/messages`.
Use the request and response format for the selected protocol.

See the [MiniMax chat guide](https://platform.acedata.cloud/documents/minimax-chat-completions-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen),
[current pricing](https://platform.acedata.cloud/services/minimax?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen), and
[application API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

## MiniMax H3 prompt enhancement and regeneration

For these Beta operations, use `https://api.acedata.cloud` as the client base
URL and pass an application API token. Both operations return a task handle
which queries `/minimax/tasks` using the returned task ID.

| Language | Client base option | Enhance a prompt | Regenerate a video |
| --- | --- | --- | --- |
| Python | `base_url` | `client.minimax.prompt_enhancement(...)` | `client.minimax.regenerate(...)` |
| TypeScript | `baseURL` | `client.minimax.prompt_enhancement(...)` | `client.minimax.regenerate(...)` |
| Go | `WithBaseURL` | `client.Minimax().PromptEnhancement(...)` | `client.Minimax().Regenerate(...)` |

Prompt enhancement uses `MiniMax-H3`, a `content` array and an integer duration
of 4–15 seconds. Pure text needs an explicit ratio. Read the enhanced text in
`response.task.content.prompt` from the handle. Regenerate uses `MiniMax-H3`
and `2K`, with either your own completed 768P H3 task ID or the original input
content and one `base_video` item. Read the regenerated video URL in
`response.task.content.url`.

[MiniMax H3 service and API definitions](https://platform.acedata.cloud/api/v1/services/minimax/?lang=en)

## Suno Beta custom models and Studio projects

Use the `suno` provider with an application API key and a client base URL of
`https://api.acedata.cloud`. Custom model creation returns a model `id` and a
training `task_id` in the same response. Use the model ID to retrieve training
status and to generate audio after the model reaches `ready`.

| Language | Create and retrieve a custom model | Create and retrieve a project |
| --- | --- | --- |
| Python | `create_custom_model`, `get_custom_model` | `create_project`, `get_project` |
| TypeScript | `createCustomModel`, `getCustomModel` | `createProject`, `getProject` |
| Go | `CreateCustomModel`, `GetCustomModel` | `CreateProject`, `GetProject` |

Keep the project's `data.id` and latest `version_id` for operations that modify
the project. Remove `Idempotency-Key` and its SDK argument from Studio project
writes; they are no longer retried automatically. If a write loses its response,
look up the original task when you have its ID, or retrieve the project and
inspect its latest version before making another change. Custom model creation
still accepts its separate optional key. See the [Studio projects guide](https://platform.acedata.cloud/documents/suno-projects-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

Custom model generation and project upload, add track, generate track, replace
section, commit candidate, and render return task handles. Poll the returned
task ID through the handle to get the final result from `/suno/tasks`.
The server queues these six project operations even when `async` is false.

For song generation, select `chirp-v6.1` or `chirp-v6.1-wild` explicitly; the API default remains `chirp-v6`. See the [song generation guide](https://platform.acedata.cloud/documents/suno-audios-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) and [current pricing](https://platform.acedata.cloud/services/suno?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

## Framework examples

- [LangChain chat](../examples/langchain/): use `langchain-openai` with the
  OpenAI-compatible Chat Completions endpoint for text, streaming, and tools.

## Architecture

All three SDKs share the same design, organised along **two axes**:

```
client
│
├── ── provider axis — one namespace per service, fully typed ──
│   ├── kling       # every Kling parameter, validated
│   ├── veo         # video generation and 1080p output
│   ├── glm
│   └── openai      # OpenAI-compatible completions & responses
│
├── ── modality axis — pick a provider at call time ──
│   ├── images      # images.generate(prompt=..., provider="flux")
│   ├── audio
│   ├── video
│   └── chat
│
└── ── cross-cutting ──
    ├── search      # Web search
    ├── tasks       # Cross-service task retrieval
    ├── files       # File uploads
    └── platform    # Applications, credentials, models, config
```

The **provider axis** is the primary surface: services in the same modality do
not share a parameter set (Kling has `cfg_scale` and `camera_control`, Flux has
`size` and `count`), so each gets a closed, precisely typed signature.

The **modality axis** is a convenience wrapper over it, for callers who just
want "generate an image" and are happy with common parameters plus a
`provider=` switch. It delegates rather than reimplementing.

### Key Patterns

- **Task-based generation**: Image/audio/video endpoints return a `TaskHandle` that polls until completion
- **SSE streaming**: Chat and OpenAI-compat endpoints support streaming via Server-Sent Events
- **Automatic retries**: The SDK does not automatically retry ACE Music submissions, Suno Studio project writes, or Tripo submissions. Other Suno calls require literal `error.retryable: true` and are not replayed after network failures or timeouts. Other transient errors use exponential backoff with jitter.
- **Error hierarchy**: Typed errors for auth, rate-limit, balance, validation, moderation, etc.
- **Dual base URLs**: calling plane (`x402.acedata.cloud`) and management plane (`platform.acedata.cloud`)
- **Pluggable payment handler**: on `402 Payment Required`, the SDK invokes an optional handler to produce the retry headers — the integration point for on-chain (x402) payments

## Scoped Account Tokens

Use a scoped Account Token for management scripts, not for generation. In the
[Account Token console](https://platform.acedata.cloud/console/platform-tokens?utm_source=github&utm_medium=referral&utm_campaign=evergreen),
choose **Custom permissions** and grant only what the script needs, such as
`applications:read` for application lookups. The Platform enforces both the
token's scopes and the account's current permissions. Existing full-permission
tokens retain their behavior.

| Operation | Python (sync or async) | TypeScript |
| --- | --- | --- |
| Discover grantable `scopes` | `client.platform.account_tokens.grantable_scopes()` | `client.platform.accountTokens.grantableScopes()` |
| Issue a token | `client.platform.account_tokens.create_scoped(scopes=["applications:read"])` | `client.platform.accountTokens.createScoped(['applications:read'])` |
| Check effective `permissions` | `client.platform.account_tokens.me()` | `client.platform.accountTokens.me()` |

Discovery and issuance require a full-permission Account Token with
`platform-tokens:write`. Pass the newly issued token to a separate client to
check its effective permissions with `me()`. Treat the entire issuance response
as a secret. The SDK does not retry issuance or fall back to creating a
full-permission token. See the [Account Token guide](https://platform.acedata.cloud/documents/platform-token?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
for grant limits and rotation.

## Platform balances and usage retention

Python and TypeScript expose application details through `client.platform.applications.get`.
Use an Account Token, not a generation API key. Legacy Proxy services are retired;
historical balances do not establish service availability. The SDK does not expose
proxy usage or service-proxy discovery helpers.
See the [application details guide](https://platform.acedata.cloud/documents/platform-application-detail?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

Application detail responses also include `exclusive_packages` for eligible owners
of service-specific usage applications. Entries include `id`, `amount`, `price`,
and `final_price`; an empty array means no exclusive offers are available. Use
an offer's `id` as the `package_id` with that application's ID in the
[create order API](https://platform.acedata.cloud/documents/platform-order-create?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen).
These offers are for individual purchases, not automatic recharge, and do not
stack with order or payment-method discounts. They do not change call pricing.

Personal [gift card](https://platform.acedata.cloud/documents/platform-gift-card?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
operations require a signed-in session or a full-permission Account Token, not a
scoped token or a generation key. The separate `recharge-cards:redeem` permission
is for redeeming a standalone code, not claiming a personal gift link. The SDK
does not provide gift card or order methods.

Application list, detail, and create responses expose `allow_overdraft`, a
read-only boolean that defaults to `false` and can only be enabled by an
administrator, not through application creation parameters. An authorized
`Usage` application may continue calling with an insufficient or negative
`remaining_amount`; a negative balance is unsettled usage. Recharges offset
that balance without resetting `used_amount`. Disabled/expired applications and
credential limits still apply. An overdraft-enabled application continues to
charge its own balance instead of switching to the global application for
insufficient funds. Otherwise `allow_consume_global` applies; after switching,
the charged global application's overdraft setting determines eligibility.
The SDK returns these fields unchanged and does not authorize overdraft locally.

Platform account usage records and billing summaries are queryable for the latest
60 days; request and response bodies are retained separately for 30 days. Records
30–60 days old still retain trace, status, timing, model, usage, and actual-charge
summaries, but their details no longer return `metadata.request`
or `metadata.response`. Body expiry does not change actual charges, usage, or
aggregate statistics. Save bodies at call time if you need longer retention.
Customer usage records omit private routing details; use the public model ID
and `trace_id` to identify a request.
The SDK has no usage-list, aggregate, or CSV-export helper; consult the existing
[usage list](https://platform.acedata.cloud/documents/platform-usage-list?utm_source=github&utm_medium=referral&utm_campaign=evergreen),
[aggregate](https://platform.acedata.cloud/documents/platform-usage-aggregate?utm_source=github&utm_medium=referral&utm_campaign=evergreen), and
[export](https://platform.acedata.cloud/documents/platform-usage-export?utm_source=github&utm_medium=referral&utm_campaign=evergreen) guides for
those account-management operations.

## Public document navigation

Use `client.platform.documents.navigation(...)` in Python (sync or async) or
TypeScript to fetch a page of the public document catalog without downloading
article bodies. The helper sends `view=navigation` and returns the server's
`count` and `items` unchanged. Use `limit` and `offset` to page through the same
filters, then group entries by `parent_id`. Parents outside the filtered catalog
are returned as `null`.

This read does not require an Account Token or an application API key. For Go
or direct HTTP use, see the [document list guide](https://platform.acedata.cloud/documents/platform-document-list?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen).
Use the [document detail endpoint](https://platform.acedata.cloud/documents/platform-document-detail?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen)
to fetch the body of a selected article by its alias or ID.

## Credit reservations and final charges

On routes that reserve Credits, the server places an initial hold against the
application balance. A reservation is not an additional fee, a quote, or a cap:
the final charge can be lower or higher, depending on actual usage and the
applicable pricing rule. SDKs do not reserve or settle Credits locally.

Chat Completions, Responses, and Messages each have a 0.1 Credit reservation.
Image, video, and embedding reservations vary by API.

| Operation | Reservation (Credits) | Current pricing |
| --- | ---: | --- |
| [MAGI video generation](https://platform.acedata.cloud/documents/magi-videos-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) | 6 | [MAGI](https://platform.acedata.cloud/services/magi?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| [Suno audio](https://platform.acedata.cloud/documents/suno-audios-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) | 0.56 | [Suno](https://platform.acedata.cloud/services/suno?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| [Suno upload](https://platform.acedata.cloud/documents/suno-upload-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) | 0.06 | [Suno](https://platform.acedata.cloud/services/suno?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| [Nano Banana images](https://platform.acedata.cloud/documents/nano-banana-images-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) | 0.35 | [Nano Banana](https://platform.acedata.cloud/services/nano-banana?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen) |
| [OpenAI image edits](https://platform.acedata.cloud/documents/openai-images-edits-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) | 0.22 | [OpenAI](https://platform.acedata.cloud/services/openai?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen) |

Trial accounts can submit concurrent requests, subject to available balance,
API key limits and each API's rate limits. A reservation reduces the balance
available to other requests while it is held. If global balance sharing is
enabled and the application cannot cover the reservation, the Platform can try
reserving against the global balance instead. At settlement the Platform refunds
any unused Credits, releases the full reservation on confirmed failure, or charges
any difference to the original balance. See the
[global balance and reservation guide](https://platform.acedata.cloud/documents/platform-application-consume-global?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

An accepted asynchronous request, a disconnect, or a timeout does not mean the
job failed. If you have the task ID, query the original task rather than submitting
it again. If settlement remains pending, give support the `trace_id`.

## Gift-card eligibility

You can create a gift card if you've completed a paid recharge, received a manual
credit from an administrator, redeemed an administrator-issued recharge card (including older
ones), or claimed a gift card whose funding the Platform verified at issuance.
You still need transferable balance in an eligible application. Signup trial
credits and credits from older gifts without verified funding are for your own
use and cannot be gifted. The Platform rechecks older gift links at claim time;
if the transferable balance is insufficient, the sender can close the gift to
recover any still-valid unclaimed amount.

## AI Chat conversations

Use an application token and configure the calling base URL as
`https://api.acedata.cloud` for AI Chat conversation requests.

| Conversation API | Python | TypeScript | Go |
| --- | --- | --- | --- |
| Production JSON | `client.aichat.create(...)` | `client.aichat.create(...)` | `client.AiChat().Create(...)` |
| Alpha JSON | `client.aichat2.create(options)` | `client.aichat2.create(options)` | `client.AiChatV2().Create(...)` |
| Alpha SSE | `client.aichat2.create_stream(options)` | `client.aichat2.createStream(options)` | `client.AiChatV2().CreateStream(...)` |

For asynchronous Alpha requests, use `"async_": True` in Python, `async: true` in
TypeScript, or `Async: &enabled` in Go. Retrieve the result through the same Alpha
resource with action `retrieve` and the ID returned by the first call.

[AI Chat conversation contract](https://docs.acedata.cloud/openapi/aichat.json)

## Paying Per Request with X402

Both SDKs expose a `paymentHandler` / `payment_handler` hook that is
called when the server returns `402 Payment Required`. Plug in
[`@acedatacloud/x402-client`](https://github.com/AceDataCloud/X402Client)
and the SDK can call any x402-enabled endpoint using on-chain USDC
instead of a Bearer token — no other code changes needed.

```typescript
import { AceDataCloud } from '@acedatacloud/sdk';
import { createX402PaymentHandler } from '@acedatacloud/x402-client';

const client = new AceDataCloud({
  paymentHandler: createX402PaymentHandler({
    network: 'base',
    evmProvider: window.ethereum,
    evmAddress: '0xYourAddress...',
  }),
});

await client.openai.chat.completions.create({
  model: 'gpt-4o-mini',
  messages: [{ role: 'user', content: 'hi' }],
});
```

In Python the hook is the same shape — any callable that returns
`{"headers": {"X-Payment": "<base64-envelope>"}}`. See
[python/README.md](../python/README.md#paying-with-x402-instead-of-a-bearer-token).

## Provider generation

Most provider-axis clients are generated for Python, TypeScript, and Go from the
pinned OpenAPI snapshots in [`scripts/specs`](../scripts/specs/) and the curated
[`scripts/services.json`](../scripts/services.json) manifest:

```bash
python3 scripts/generate_providers.py \
  --manifest scripts/services.json \
  --specs scripts/specs \
  --languages python,typescript,go
```

Kling, OpenAI, Serp, ShortURL, WebExtrator, and Veo remain hand-written because
they contain validation or helper behavior that the selected OpenAPI operations
do not fully express. The private Digital Human service is excluded from the
public provider manifest and all three SDKs. CI reruns the generator and requires
a clean working tree.

The older files in [spec/overlays](../spec/overlays/) are inactive design artifacts;
they are not generator inputs and cover only the original nine domains.

## Contract synchronization

PlatformBackend's daily ecosystem CronJob prepares incremental capability PRs
using a pinned Backend source. Existing CI and human review gate each update.
The previous dispatch/Copilot sync workflows are retired.

For an offline preview, use a clean SDK checkout and a PlatformBackend checkout at
the source SHA:

```bash
python3 scripts/sync_from_platformbackend.py --backend-dir ../PlatformBackend --services flux
python3 scripts/generate_providers.py --manifest scripts/services.json --specs scripts/specs --languages python,typescript,go
```

The curated manifest is not expanded automatically. New endpoints and the six
hand-written client families above need review; missing or moved operations fail
before any snapshot is written. A schema removal or stricter parameter may be a
breaking API change, so generated PRs remain drafts until compatibility is checked.

## Daily capability updates

PlatformBackend `ecosystem.py` is the only scheduled coordinator.
One daily Kubernetes Job reviews Backend docs and API changes with Claude Code,
updates existing files, and creates or updates one reviewable PR per repository.
It never merges PRs or duplicates the Backend guide tree. Normal CI and review
remain required; publication and sub-repository mirroring run after merge.

## Native Zapier application

The [Ace Data Cloud Zapier application](https://github.com/AceDataCloud/AceDataCloudZapier)
has its own source, package and release workflow. It provides named Suno music
generation and original-task recovery actions alongside chat. Follow its
[English guide](https://github.com/AceDataCloud/AceDataCloudZapier/blob/main/README.md)
or [Chinese guide](https://github.com/AceDataCloud/AceDataCloudZapier/blob/main/readme/README_zh_Hans.md)
for actual publication status, account connection and billing boundaries.

The application is source-only until its private upload and public review are
verified; this link is not a Zapier installation or listing. SDK clients do not
embed or maintain a second copy of the Zapier application.

## MiMo

`mimo-v2.6-pro` and `mimo-v2.6-flash` are model identifiers for the existing OpenAI-compatible `client.openai.chat.completions.create` interface in Python/TypeScript (and the corresponding Go client), including streaming. Check the live console catalog, service status and account access before using it. Use `max_completion_tokens`, preserve captured assistant `reasoning_content` during tool continuations, and use only function tools with `tool_choice=auto`. This does not enable MiMo on Responses or Messages.

### GPT Image 2.6 native GIF

GIF generation and editing are available for `gpt-image-2.6-flare`, its `:reverse`/`:official` variants, and all `gpt-image-2.6-sunburst` variants.  Use `output_format="gif"` in Python, `outputFormat: "gif"` in TypeScript, or `OutputFormat: "gif"` in Go. Frame controls are `frame_count`/`frame_duration_ms` (Python), `frameCount`/`frameDurationMs` (TypeScript), and `FrameCount`/`FrameDurationMS` (Go).

GIF defaults to a 512x512 preview, 9 frames and 200 ms per frame; actual dimensions may be adjusted by the model. The static 4K presets (`3840x2160`, `2160x3840`) remain supported for PNG/JPEG/WebP generation and editing on all 2.6 variants. GIF has separate size/frame constraints.

GPT Image 2.6 supports `complexity="low"|"medium"|"high"` (omitted: model default high). Static edits accept `markup`: a PNG with transparent pixels, matching the first reference after orientation, up to 16,777,216 pixels per image and 40MB for the annotation. JSON accepts an HTTPS URL, PNG data URL or an object containing only `image_url`; multipart accepts an annotation file. Do not combine markup with mask, GIF or prompt_rewriter. GIF frame count is 2–16; frame duration is 20–655350ms, rounded to 10ms. GIF rejects masks, custom compression and partial streaming. Pricing is unchanged.


## ACE Music

ACE Music turns a prompt or your own lyrics into two MP3 candidates and offers a separately priced lyrics assistant. Check [current pricing](https://platform.acedata.cloud/services/acemusic?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen), then [copy your General Application API key](#get-your-ace-data-cloud-api-key) and set `ACEDATACLOUD_API_TOKEN` to the raw value.

### Quickstart: generate a song from a prompt

Submit once (requires `curl` and `jq`). The responses below are excerpts; use the task ID and audio URLs from your own request.

```bash
receipt=$(curl --fail-with-body --silent --show-error https://api.acedata.cloud/acemusic/audios \
  -H "Authorization: Bearer $ACEDATACLOUD_API_TOKEN" \
  --json '{"action":"generate","model":"acemusic-v1.1","custom":false,"prompt":"一首关于坐末班车回家的中文民谣，木吉他伴奏，温暖而充满希望","async":true}')
printf '%s\n' "$receipt"
```
```json
{
  "task_id": "ae17781e-b4cd-4ad9-869a-34b8cf96b057",
  "trace_id": "3102971e-7f6a-473c-8255-ba1e8eace89e",
  "status": "created"
}
```

Look up the task using the returned `task_id`:

```bash
TASK_ID=$(jq -er '.task_id | strings | select(length > 0)' <<< "$receipt") &&
  curl --fail-with-body --silent --show-error https://api.acedata.cloud/acemusic/tasks \
    -H "Authorization: Bearer $ACEDATACLOUD_API_TOKEN" \
    --json "$(jq -nc --arg id "$TASK_ID" '{action:"retrieve",id:$id}')"
```

Pending response excerpt (`id` and partial results omitted):

```json
{"type":"audios","state":"processing","status":"processing"}
```

Repeat that lookup for the same ID until it completes. Play or download the two MP3s at `response.data[].audio_url`:

```json
{
  "id": "ae17781e-b4cd-4ad9-869a-34b8cf96b057",
  "type": "audios",
  "state": "succeeded",
  "response": {
    "success": true,
    "status": "succeeded",
    "data": [
      {"audio_url":"https://cdn.acedata2.cloud/acemusic/ae17781e-b4cd-4ad9-869a-34b8cf96b057-3966103b-b0e3-4799-aa6d-b90dfc3e30ee.mp3"},
      {"audio_url":"https://cdn.acedata2.cloud/acemusic/ae17781e-b4cd-4ad9-869a-34b8cf96b057-51b08e57-a990-4aaf-9418-fe3750a833f1.mp3"}
    ]
  }
}
```

### Submission recovery

Remove `Idempotency-Key` from song and reference asset submissions (`idempotency_key` in Python, `idempotencyKey` in TypeScript, `IdempotencyKey` in Go). The SDK does not automatically retry those writes or lyrics submissions. If a receipt, lookup, or callback reports `submission_unknown`, stop polling and save the task ID, trace ID, and error for support. This status does not mean success or failure. If you lose the response without getting an ID, check task history instead of replaying the submission. Deduplicate callbacks by task ID and status so a later final notification is not discarded. `partial_failed` is terminal, but any completed tracks are still usable.

For custom generation, pass `custom=true` with `lyric`, `style`, and `title`. The `style` field for custom generation, cover, and mashup allows up to 1,000 Unicode code points after trimming.

For `acemusic-v1.1` custom generation, cover, or mashup, set `style_influence` (Python), `styleInfluence` (TypeScript), or `StyleInfluence` (Go) to a whole number from 1 to 100; omission uses the server default of 80. A mashup takes two or three distinct, compatible tracks you own, identified by their track IDs, not task IDs. `audio_influence` remains a separate control for cover and mashup.

For an image-guided song, import the image, poll the asset task, and pass the returned asset ID and `image` type to v1.1 idea generation. Reuse an available image ID across songs. If it expires, reimport the original image and use the new ID. [Song generation guide](https://platform.acedata.cloud/documents/acemusic-audios-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Reference asset guide](https://platform.acedata.cloud/documents/acemusic-assets-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) · [Current pricing](https://platform.acedata.cloud/services/acemusic?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen)

The ACE Music provider also has a typed `tasks`/`Tasks` method for retrieve,
retrieve_batch and list. History accepts type (`audios`/`lyrics`), creation-time
bounds, and either page/page_size or limit/offset. Do not mix pagination shapes;
unset page fields remain omitted so offset queries stay valid.

## Tripo 3D

Tripo generates 3D models from text or reference images and can process or animate existing models. Check [current pricing](https://platform.acedata.cloud/services/tripo?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen), then [copy your General Application API key](#get-your-ace-data-cloud-api-key) and set `ACEDATACLOUD_API_TOKEN` to the raw value.

### Quickstart: generate a GLB from text

Submit once. The responses below are excerpts from the public examples; use the ID returned by your own request.

```bash
curl -X POST https://api.acedata.cloud/tripo/generations \
  -H "Authorization: Bearer $ACEDATACLOUD_API_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"model":"v3.1-20260211","prompt":"A simple robot with arms outstretched","async":true}'
```
```json
{"task_id":"00000000-0000-4000-8000-000000000001"}
```

Query the original task by ID:

```bash
curl -X POST https://api.acedata.cloud/tripo/tasks \
  -H "Authorization: Bearer $ACEDATACLOUD_API_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"action":"retrieve","id":"00000000-0000-4000-8000-000000000001"}'
```
```json
{"id":"00000000-0000-4000-8000-000000000001","type":"generations","progress":25}
```

Repeat that lookup for the same ID. On success, download the GLB from `response.data[0].model_url`:

```json
{
  "id": "00000000-0000-4000-8000-000000000001",
  "type": "generations",
  "progress": 100,
  "response": {
    "success": true,
    "task_id": "00000000-0000-4000-8000-000000000001",
    "data": [
      {
        "id": "00000000-0000-4000-8000-000000000002",
        "model_url": "https://cdn.acedata2.cloud/tripo/b0c52df3-d13c-416d-881c-b088dd1d238c-model.glb",
        "format": "GLB"
      }
    ]
  }
}
```

Remove the retired `Idempotency-Key` argument from Tripo generation, model, and animation submissions. The SDK does not retry these writes automatically. If a submission is uncertain, check the original task rather than submitting it again. See the [Tripo task guide](https://platform.acedata.cloud/documents/tripo-tasks-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) for lookup by ID or trace ID and batch lookup.

All three SDKs expose these operations through the `tripo` provider: `generate`, `models`, `animations`, and `tasks` (`Generate`, `Models`, `Animations`, and `Tasks` in Go). Model import uses `action="import"` and `model_url`; rig checks use `action="rig_check"` and `model_id`, and return `riggable`.
