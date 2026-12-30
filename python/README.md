# AceDataCloud Python SDK

Official Python client for the [AceDataCloud API](https://platform.acedata.cloud?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen).

## Get your Ace Data Cloud API key

1. Open [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen). Sign in, or register an account first.
2. Find the **General Application** card. If the card shows **Create API Key**, select it to create your first key. A general key can use the services available to your account. Each dedicated application key is scoped to its service. Check the required service/model access and [current pricing](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen).
3. Use your saved application key or choose **Manage Keys → Create**. Protected keys are shown only once. Save the raw value privately when issued. A masked preview cannot authenticate requests. Pass only the raw value to the SDK, without spaces, quotation marks or `Bearer `. Confirm the application balance can cover the request; any trial allowance is whatever your account displays. A `platform-...` account token cannot replace this generation key.

![Copy the General application API key](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

See the [detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en) for permissions, limits and expiration.

Save the key in the client's credential store or the environment variable shown below. Never put it in a prompt, shared workflow, screenshot, or Git commit. If authentication fails, check the full copied value, application/service access, expiration, usage limit, and balance before creating another key.

Use this application key for API requests. SDK account-management methods require the separate credential described in their management documentation; do not interchange it with the API key. The optional x402 payment flow below is a separate way to pay for supported requests.

## Installation

```bash
python -m pip install acedatacloud
export ACEDATACLOUD_API_TOKEN="YOUR_APPLICATION_API_KEY"
```

## Quick Start

```python
from acedatacloud import AceDataCloud

client = AceDataCloud()
response = client.openai.chat.completions.create(
    model="gpt-5.5",
    messages=[{"role": "user", "content": "Hello!"}],
)
print(response["choices"][0]["message"]["content"])
```

Recorded response excerpt from the public [Chat Completions guide](https://platform.acedata.cloud/documents/openai-chat-completions?lang=en); text and usage vary:

```json
{
  "model": "gpt-5.5",
  "choices": [{"index": 0, "message": {"role": "assistant", "content": "Hello! What can I help you with today?", "refusal": null, "annotations": []}, "finish_reason": "stop"}],
  "usage": {"prompt_tokens": 7, "completion_tokens": 13, "total_tokens": 20}
}
```

The reply is in `choices[0].message.content`.

## Optional project keys

For independently revocable credentials, use **Keys / Manage Keys → Create** and review allowed APIs, limits and expiration in the [key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en).

## Unified chat protocols

| Method | Protocol |
| --- | --- |
| `client.chat.completions.create(...)` | `/v1/chat/completions` |
| `client.responses.create(...)` | `/v1/responses` |
| `client.chat.messages.create(...)` | `/v1/messages` |

These methods use Bearer authentication and preserve explicit model IDs without
fallback. Choose a protocol published for your model; a single API's suggestions
are not the entire catalog. `AsyncAceDataCloud` exposes the same methods. All
three support `stream=True`; await the async method before iterating its async
stream. Existing `client.openai` methods keep their original routes. Calls use
your application balance according to current pricing.

## Streaming

```python
for chunk in client.openai.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Tell me a story"}],
    stream=True,
):
    print(chunk.get("choices", [{}])[0].get("delta", {}).get("content", ""), end="")
```

## Async Usage

For a runnable LlamaIndex workflow, see [search, extraction and cited retrieval](examples/llamaindex/README.md)
([中文](examples/llamaindex/README.zh-CN.md)). It uses the published SDK, runs offline by default,
and includes a read-only hosted MCP discovery command.

```python
import asyncio
from acedatacloud import AsyncAceDataCloud


async def main():
    client = AsyncAceDataCloud()
    result = await client.search.google(query="Python SDK")
    print(result)
    await client.close()


asyncio.run(main())
```

## Resources

| Resource | Description |
|----------|-------------|
| `client.openai` | OpenAI-compatible chat completions and responses |
| `client.chat` | Native chat messages |
| `client.images` | Image generation (Flux, Seedream, Nano Banana, etc.) |
| `client.audio` | Music generation (Suno) |
| `client.video` | Video generation (Luma, Sora, Veo, etc.) |
| `client.search` | Web search (Google SERP) |
| `client.face` | Face analysis & transformation (swap, beautify, age, cartoon) |
| `client.shorturl` | Short URL creation |
| `client.tasks` | Cross-service async task polling |
| `client.files` | File uploads |
| `client.platform` | Applications, credentials, [scoped Account Tokens](../README.md#scoped-account-tokens), models, configuration, and [public document navigation](../README.md#public-document-navigation) |

## Saved AI Chat conversations

`client.aichat.create(...)` calls `/aichat/conversations`. Omit `action` or use
`action="chat"` to generate an answer; both `model` and `question` are required
and the selected model's pricing applies. Save a conversation before managing it:

```python
conversation = client.aichat.create(model="gpt-5.5", question="Hello!", stateful=True)
print(conversation["answer"])
saved = client.aichat.create(action="retrieve", id=conversation["id"])
print(saved["messages"])
```

The case-sensitive actions `retrieve`, `retrieve_batch`, `update` and `delete`
cost **0 Credits** and do not require `model` or `question`:

| Action | Required selector | Result |
| --- | --- | --- |
| `retrieve` | `id` | Saved conversation, including `messages` |
| `retrieve_batch` | `ids`, `user_id` or `application_id` | `items` and `count` |
| `update` | `id`; supply `title`, `messages`, or both | `id`, `title` and `messages` |
| `delete` | `id` | `id` and `deleted: true` |

An update's `messages` replaces the entire history; deletion is irreversible.
`AsyncAceDataCloud` supports the same arguments with `await`. These v1 actions do
not include v2's `share`/`unshare`. See the
[AI Chat guide](https://platform.acedata.cloud/documents/aichat-conversations-integration?lang=en)
and [current pricing](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen).

## Chat usage and billing

Accepted model requests through Chat Completions, Responses, and Messages are
billed by the selected model's input, output, and cache usage, not a fixed fee
per request. Switching protocol formats does not change this to per-call billing
or guarantee that a model accepts that format. Consult current model prices and
`usage.cost` for the charge; the SDK preserves reported usage without recalculating it.

- Chat Completions `prompt_tokens` includes reported cached tokens.
- Responses `input_tokens` includes reported cached tokens.
- Messages `input_tokens` excludes separately reported `cache_read_input_tokens`
  and `cache_creation_input_tokens`; those dimensions are charged separately.

Do not add cached tokens to the input total again for Chat Completions or
Responses, or treat Messages input alone as the full input/cache usage.

## Public Chat Completions models

Pass these public IDs to `client.openai.chat.completions.create(model=..., messages=...)`
(or `await` with `AsyncAceDataCloud`); use `stream=True` for streaming. The SDK
passes model-specific fields through without rewriting model IDs or enforcing a catalog.

- `gpt-6.1-terra`: supports text/image input, streaming, function tools, and
  structured output. Use `reasoning_effort="low"` initially; supported levels are
  `low`, `medium`, `high`, `xhigh`, and `max`, not `none` or `minimal`. Responses uses
  `reasoning={"effort": "low"}` instead. Inputs over 272,000 tokens use long-context
  pricing; consult current prices and reported usage.
- `claude-opus-5-5`: supports text and streaming Chat Completions with `n=1`.
  Omit `temperature` and `top_p` to use model defaults; do not set temperature below
  1 or a non-default top-p. Use `tool_choice="auto"`, not forced tools. For native
  thinking blocks, signatures, and native tool semantics, use `client.chat.messages`.
- `gemini-4-neon` supports Chat Completions, streaming and function calling.
  Reserve output tokens for both reasoning and the final reply.
- `gemini-4-argon`: supports text and streaming Chat Completions. Thinking can
  consume output budget; Google recommends at least `max_tokens=32768` for ordinary
  tasks. This does not expose Interactions background long-output functionality.
- `kimi-k3.1-pro`: always reasons; pass `reasoning_effort="low"`, `"high"`, or `"max"`.
  Do not disable reasoning. Keep the full assistant message, including
  `reasoning_content` and `tool_calls`, in multi-turn and tool-call history.
  The existing `kimi-k3` alias remains available; use `reasoning_effort="max"` for it.

Check current account access and prices before calling. A model's advertised
context size does not guarantee the platform's per-request limit.

## Gemini and GPT-6.2 / GPT-6.3 protocols

The unified Chat Completions, Responses and Messages methods accept
`gemini-3.8-flash`, `gemini-4-argon`, `gemini-4-carbon`, `gemini-4-hydrogen`,
`gemini-4-neon`, `gpt-6.3-astra`, `gpt-6.2-astra` and `gpt-6.2-sol` without rewriting their IDs.
Account access and current model prices still apply.

For Gemini Responses, omit `store` or set `store=False`, omit
`previous_response_id`, and keep conversation history in `input`. The client must
execute function tools, retain the previous input and complete output items, and
append `function_call_output` with the matching `call_id`. Read ordinary text from
`output` message items' `output_text` blocks, or streaming text from
`response.output_text.delta` events. See the
[Responses guide](https://platform.acedata.cloud/documents/openai-responses?lang=en).

For GPT-6.2 and GPT-6.3 Astra, start with `reasoning_effort="low"` in Chat Completions or
`reasoning={"effort": "low"}` in Responses. Supported levels are `low`, `medium`,
`high`, `xhigh` and `max`, not `none` or `minimal`. Inputs over 272,000 tokens use
long-context pricing; the advertised context size does not override request limits.

## Native Claude Messages

`claude-sonnet-5-5` also supports `client.chat.completions.create(...)` at
`/v1/chat/completions`, including streaming. Use `base_url="https://api.acedata.cloud"`
and an application API key. Read Chat Completions text from
`response["choices"][0]["message"]["content"]`; use Messages for native thinking
blocks, signatures and tool semantics. See the
[Chat Completions guide](https://platform.acedata.cloud/documents/claude-chat-completions?lang=en)
and [Messages guide](https://platform.acedata.cloud/documents/claude-messages?lang=en).

For structured output, pass
`output_config={"format": {"type": "json_schema", "schema": your_schema}}` to
`client.chat.messages.create(...)`. Read the generated JSON from Messages `content`
text blocks; this does not change the response envelope or increase `max_tokens`.

Thinking and output configuration are passed through without SDK model-specific
enum or combination checks. The selected model determines which values it accepts.
For the beta `display: "updates"` mode, set the required header on a dedicated
client (client headers apply to every request):

```python
with AceDataCloud(
    headers={"anthropic-beta": "thinking-display-updates-2026-08-18"},
) as client:
    response = client.chat.messages.create(
        model="claude-sonnet-5-5",
        messages=[{"role": "user", "content": "Explain this code."}],
        thinking={"type": "adaptive", "display": "updates"},
        output_config={"effort": "high"},
    )
```

`AsyncAceDataCloud` accepts the same header and fields. Streaming and
`client.chat.messages.count_tokens(...)` also preserve thinking configuration.
Parameter pass-through does not guarantee model support; API errors are returned
through the SDK's normal error handling.

### Claude Fable 5.2

Use the exact model ID `claude-fable-5-2`. Native Messages preserves thinking and
tool content blocks. Omit `temperature`, `top_p` and `top_k`; adaptive thinking is
always enabled, and the output budget covers thinking plus the final answer.
For tools, use `tool_choice={"type": "auto"}`, not `any` or a forced tool.
Fable 5.1 and Fable 5 remain separate model IDs; upgrade by changing `model` explicitly.
Count Tokens and Responses are not published for this model. Consult the
[current model page](https://platform.acedata.cloud/models/claude-fable-5-2?m=chat)
for account availability and package-dependent prices; model discovery alone does
not guarantee a successful generation.

```python
with AceDataCloud() as client:
    response = client.chat.messages.create(
        model="claude-fable-5-2",
        messages=[{"role": "user", "content": "Explain this code."}],
        max_tokens=4096,
        output_config={"effort": "high"},
    )
```

The asynchronous client accepts the same model and fields.

## OpenAI Embeddings

```python
result = client.openai.embeddings.create(
    model="text-embedding-3-small",
    input="The food was delicious and the waiter...",
)
```

Supported models are `text-embedding-3-small` and `text-embedding-3-large`.
When migrating an existing index,
regenerate its vectors and rebuild the index; do not mix old and new model vectors.

## Image Generation (with Task Polling)

```python
# Default provider (nano-banana)
task = client.images.generate(prompt="A sunset over mountains")
result = task.wait()  # polls until complete
print(result["image_url"])

# Use a specific provider
flux_task = client.images.generate(prompt="A sunset over mountains", provider="flux")
```

### Nano Banana 3

The native `client.nano_banana.generate` also accepts `model="nano-banana-3"`
for generation and reference-image editing at 1K, 2K, 4K, or 8K. Only
Nano Banana 3 supports `resolution="8K"`; it has no `:official` variant.
Use `aspect_ratio` for the frame: the expanded choices are
`21:9`, `5:4`, `4:5`, `1:4`, `4:1`, `1:8`, and `8:1`; support depends on the
model, and Nano Banana 3 supports the four long ratios. For square images,
1K / 2K / 4K / 8K produce 1024 / 2048 / 4096 / 8192 pixel sides.

Nano Banana 3 costs 0.28 Credits per successful image at 1K or 2K,
0.44 Credits at 4K, and 0.71 Credits at 8K. `count` requests 1–4 images (default 1); settlement uses
successful outputs, not the requested count. See the
[English Nano Banana guide](https://platform.acedata.cloud/documents/nano-banana-images-integration?lang=en)
and [current pricing](https://platform.acedata.cloud/services/nano-banana?tab=pricing).
For Gemini's native format instead, use `client.gemini.generate_content` with
`model="gemini-nano-banana-3"`; see the [Gemini API reference](https://platform.acedata.cloud/documents/gemini-generate-content-api?lang=en).
Use your [General application API key](#get-your-ace-data-cloud-api-key), not an account token;
see the [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en).

The returned handle polls `/nano-banana/tasks` for the original task ID.
After `task.wait()`, `task.urls()` exposes completed `data[].image_url` values;
the synchronous and asynchronous clients use the same native request fields.

Only Nano Banana 3 accepts `background="auto"`, `"opaque"`, or `"transparent"`;
transparent output is a PNG with an Alpha channel. For reference-image layer
splitting, call the native method with `action="edit"`, `model="nano-banana-3"`,
your `image_urls` and `prompt`, `layers=True`, and `count=1`. Omit `background`
or use `"auto"` or `"opaque"`, not `"transparent"`. Wait on that same handle;
read `response.data` in the returned task state and composite its `image_url`
values in ascending `z_index` order. Index 0 is the opaque base with occluded
areas filled in; later PNGs are transparent foregrounds sharing the same canvas.
One successful layer set is billed once at the selected resolution, not per layer.
`layers=None` (the SDK default) omits the field; explicit `False` is preserved.

### Nano Banana 2.1

For edits on every Nano Banana model, omit `aspect_ratio` to let the model use
the reference image's frame. `resolution` independently selects the resolution
tier; exact pixel dimensions depend on the model. Explicit `aspect_ratio="auto"`
selects the closest supported preset when the prompt specifies a ratio,
orientation or layout; otherwise edits use the reference-image frame strategy
and generation uses the default frame. A prompt asking only for higher clarity
or 2K also uses the reference-image strategy. Set a specific ratio for a fixed frame.

Select `model="nano-banana-2.1"` explicitly for generation or editing at
1K, 2K, or 4K. Omitting `model` still uses `nano-banana`; there is no
`nano-banana-2.1:official` variant.

```python
task = client.nano_banana.generate(
    action="generate",
    model="nano-banana-2.1",
    prompt="A blue ceramic vase on a cream background",
    resolution="2K",
    aspect_ratio="1:1",
)
task.wait()
image_urls = task.urls()

edit_task = client.nano_banana.generate(
    action="edit",
    model="nano-banana-2.1",
    prompt="Change the vase to green; preserve the background",
    image_urls=image_urls,
    resolution="4K",
)
edit_task.wait()
```

`AsyncAceDataCloud` exposes the same parameters (await `generate` and `wait`).
The public model ID also works with `client.openai.images.generate(...)` and
`client.openai.images.edit(...)`; those use the OpenAI-compatible fields
(`image` for editing) and return response dictionaries, not task handles.

### GPT Image 2.5 / 2.6 quality

`client.openai.images.generate(...)` and `.edit(...)` pass `quality` through
unchanged. GPT Image models accept `auto`, `low`, `medium`, and `high`;
2.5 and 2.6 Flare/Sunburst models (including `:reverse` and `:official`
variants) additionally accept `xhigh` and `max`.

For both methods, `:reverse` is an explicit alias of the corresponding
unsuffixed Flare/Sunburst model. Pass the complete model ID unchanged, such as
`gpt-image-2.6-flare` or `gpt-image-2.6-sunburst:reverse`; do not use the
incomplete `gpt-image-2.6`. The SDK does not select a fallback.
The server may use GPT Image 2.5 Flare during automatic recovery for 2.0 / 2.5
reverse models, while preserving the requested model and per-successful-image
billing; 2.6 does not configure cross-model substitution.
`gpt-image-2`, both 2.5 models, and their `:reverse` aliases have a base price
of **0.19 Credits per successful image**. The 2.6 Flare/Sunburst models and their
`:reverse` aliases have a base price of **0.22 Credits per successful image**.
Official-channel requests are billed by actual token usage, not a fixed fee per
image; 2.6 uses the same official rates as 2.5. Check current account pricing and
usage records for final charges.

Both 2.6 models use the existing raster parameters: `output_format` is `png`,
`jpeg`, or `webp` (plus GIF for GPT Image 2.6; SVG is not supported), and `size` is `auto` or `WIDTHxHEIGHT`.
Explicit dimensions must be multiples of 16, with a longest side of at most
3840, 655,360–8,294,400 total pixels, and an aspect ratio of at most 3:1.
Use `edit` for image URLs and `edit_multipart` for local files. The multipart
method accepts a list of filename and bytes pairs for `images` and an optional
filename and bytes pair for `mask`. It is also available on the async client.

```python
from pathlib import Path

result = client.openai.images.edit_multipart(
    prompt="Add a hat",
    model="gpt-image-2.6-flare",
    images=[("reference.png", Path("reference.png").read_bytes())],
)
```

## Maestro Video Production

Use the provider client to request one finished video in one language:

```python
task = client.maestro.generate(
    prompt="Explain vector databases to beginners in 20 seconds",
    langs=["en"],
    aspect="9:16",
    duration=20,
    scenario="narrated",
)
result = task.wait()
```

`langs` defaults to `["zh-cn"]` and must contain exactly one language; create
separate tasks for other languages. The completed result contains one video in
`response.data.variants`. `AsyncAceDataCloud` supports the same parameters;
await both `generate` and `wait`. To revise a video, use `action="remix"`,
`"edit"`, or `"extend"` with `ref_task_id=task.id`.

There is no quality tier: all videos use 1080p/30fps and target durations of
5–300 seconds. Successful tasks cost **0.7 Credits per actual delivered second**,
with integer billed seconds capped at the requested duration (falling back to
that duration if it cannot be read). All scenarios, actions, and languages have
the same rate; failed tasks and `/maestro/tasks` polling are free.

`style` accepts a freeform visual hint as well as named presets. `voice` accepts
named voice presets or a 32-character hexadecimal voice `reference_id`; pass it
unchanged. Existing `MaestroStyle` and `MaestroVoice` type aliases remain available.

## Producer action-specific inputs

`client.producer.generate(action="generate", prompt="A jazz song")` uses inspiration
mode (`custom=False` by default). For custom vocals, set `custom=True` and provide
`lyric`; for custom instrumental music, set `custom=True, instrumental=True` without
inventing lyrics or a prompt. Extensions require `audio_id`, positive `continue_at`
(seconds, including fractions), and `lyric` unless instrumental. Covers, variations,
section replacement, vocal/instrument swaps, and stems require the source `audio_id`.
`lyric` and `prompt` are no longer required for every action. Async clients accept
the same fields; generation still returns a task handle.

## WebExtrator navigation and cache

`client.webextrator.extract(...)` and `.render(...)` accept `cookies`,
`bypass_cache`, and `cache_ttl_seconds`. Each cookie requires `name`, `value`, and
`domain`; optional fields are `path`, `expires` (Unix seconds), `httpOnly`, `secure`,
and `sameSite` (`Strict`, `Lax`, or `None`). Keep cookie values out of logs and Git.

The server defaults `wait_until` to `load`, navigation `timeout` to 30 seconds,
and cache TTL to 3600 seconds. `timeout` must be a positive integer; `delay` and
`cache_ttl_seconds` must be nonnegative integers. `bypass_cache=True` skips cache
reads but can still cache the fresh result; `cache_ttl_seconds=0` disables caching
that result. Omitted options remain omitted; async clients use the same fields.

## Kling reference-video billing

Pass `video_list=[{"video_url": reference_url, "refer_type": "feature"}]`
to `client.kling.generate` with `model="kling-o1"` or `"kling-v3-omni"`.
Reference videos use a separate billing tier: **1.202 Credits/second** in `std`
mode and **1.602 Credits/second** in `pro` mode. For a 5-second O1 result,
`std` / `pro` cost **4.005 / 5.340 Credits** without a reference video, or
**6.010 / 8.010 Credits** with one.

`refer_type="base"` (the default) edits may follow the reference video's length;
billing uses the actual output duration rounded to the nearest integer second.
`refer_type="feature"` uses the requested `duration`. Read
`response["usage"]["reference_video_seconds"]` for the final billed seconds;
the request-time estimate can differ from the final charge. This is response
usage, not a request parameter. Image references and first/last frames alone do
not trigger reference-video billing. Do not combine `video_list` with
`generate_audio=True`. `AsyncAceDataCloud` uses the same fields with `await`.

## Suno music processing

For new songs and Studio projects, choose `chirp-v6.1` for standard creation or
`chirp-v6.1-wild` for variation in style and instrumentation. The V6 models
`chirp-v6`, `chirp-v6-wild` and `chirp-v6-mini` are also available. If omitted for song generation, the server defaults to
`chirp-v6`; the SDK leaves the field unset. Existing model IDs remain accepted
at their original rates. Check [current Suno pricing](https://platform.acedata.cloud/services/suno?tab=pricing)
and the [song guide](https://platform.acedata.cloud/documents/suno-audios-integration?lang=en).

For `action="remaster"`, omit `model` and pass the source `audio_id`.
`variation_category` accepts `subtle`, `normal` (server default), or `high`.
Remaster results may omit `model`; read the actual result rather than assuming
V6 was used. Keep the original task ID for queries after a timeout.

### Replace a section

Use the completed song's `data[].id`, not the task ID. Listen to the source and
use `client.suno.timing(audio_id=...)` to choose a complete phrase; replace the
example ID and 30–50 second interval with your own. Supply only the local new
lyrics, preferably the same text in `lyric` and `prompt`, not the whole song.

```python
local_lyrics = "Evening winds along the quiet lane\nCarry our story home again"
task = client.suno.generate(
    action="replace_section",
    audio_id="YOUR_COMPLETED_AUDIO_ID",
    model="chirp-v6",
    lyric=local_lyrics,
    prompt=local_lyrics,
    replace_section_start=30.0,
    replace_section_end=50.0,
    replace_section_result_mode="full_song",
)
result = task.wait()
songs = result["response"]["data"]
```

Omitting `replace_section_result_mode` uses the server's `full_song` default:
two complete songs, with no further `concat`. Listen to both results and check
`audio_url`, `duration`, new words and transitions. Success does not guarantee
word-for-word lyrics or the original duration; the `duration` request field
cannot lock a replacement's length. Returned `lyric` is metadata, not a
transcription, and may be empty if source lyric timing is unavailable.

For another edit, use the selected complete song's `id` and recheck its timing;
do not reuse old coordinates or send its whole returned lyric as local input.
For manual selection, request `replace_section_result_mode="candidates"`, then
call `client.suno.generate(action="concat", audio_id=selected_candidate_id)` and
wait for the complete song. Candidates are unstitched clips, possibly with context.
If results still sing old words or grow too long, check the source, interval and
local lyrics, then the other result; more polling cannot change completed audio.
Keep the task ID, source ID, request and result audio for support. Async clients
use the same fields with `await` and `await task.wait()`.

### Processing charges

Standard successful-request charges are **0.56 Credits** for `action="stems"`
(vocals and accompaniment together count once), **0.08 Credits** for
`client.suno.lyrics(...)` (multiple candidates still count once), and **0.15 Credits**
for `client.suno.voices(...)`. Failed requests are not charged; applicable discounts
follow the actual bill. `all_stems`, `extract_stem` and other actions have their own
prices, not the `stems` rate.

`client.suno.persona(name=..., audio_id=...)` creates a singer style with
`POST /suno/persona`; creation still follows the endpoint's pricing rules.
Listing with `GET /suno/persona` and deleting with `DELETE /suno/persona` are
free and require no extra billing-bypass header. Normal API authentication
still applies. The SDK currently provides only the creation helper; listing
and deletion require direct HTTP requests, not calls to `.persona(...)`.
The async creation helper uses the same fields with `await`.

For a private voice created by `client.suno.voices(...)`, upload the original
song with `client.suno.upload(audio_url=source_url, persona_id=persona_id)`.
This field is supported only for standard uploads (the default), not
`mode="enhanced"`. After upload succeeds, use `upload["data"]["audio_id"]` and
the same `persona_id` in `client.suno.generate(action="upload_cover", ...)`.
Do not reuse a song ID uploaded without that voice association. Voice creation,
upload, and cover must use the same service channel. `vocal_gender` is not
required and cannot replace `persona_id`. Async clients use the same fields.

Before a cover or extension, optionally call
`client.suno.availability(audio_id=audio_id)` (or `await` with `AsyncAceDataCloud`).
Use the song's `audio_id` from a completed task, not its `task_id`. This is a
synchronous API-token-authenticated check, currently without a Credits charge;
it returns the response dictionary directly, not a task handle to poll.
To check a persona instead, call `client.suno.availability(persona_id=persona_id)`
with the original application and caller identity on a route supporting persona
checks. Send exactly one ID. `result["data"]["available"]` may be `False` for a
verified private cloned voice whose associated account is offline; check again
later. `True` is positive evidence, not a guarantee of later generation success.
An inconclusive check returns an error, including `503 availability_unknown`;
never convert an error into `False`. Preserve the error code and trace ID.

Suno requests are automatically retried, within `max_retries`, only when the
response contains the literal boolean `error.retryable: true`. False, omission,
a network failure or a timeout does not permit automatic resubmission. Recover
an uncertain submission by querying its original `task_id`, not creating a new
song. See the [Suno guide](https://platform.acedata.cloud/documents/suno-audios?lang=en).

Use `client.suno.generate(custom=True, lyric=..., style=..., negative_tags=...)`
for custom-mode music. `negative_tags` describes styles or genres to exclude;
there is currently no fixed character limit, but overly long input may still
fail, so keep it concise. The SDK passes the string through without truncation.
`AsyncAceDataCloud` accepts the same fields with `await`.

A downloadable audio file does not guarantee that its `audio_id` remains usable
for covers, extensions or stem separation. If processing returns
`suno_processing_unavailable`, keep the original `task_id` (the task handle's
`id`, when available) and the error's `trace_id` for support. The related codes
`suno_model_unavailable` and `suno_processing_failed` mean the selected model is
unavailable for that operation or processing returned no audio, respectively.
Suno can also return `api_error` with the message
`the account may have been offline`; this is a server error, not an SDK
authentication error.
These HTTP 500 errors retain their `code`, `trace_id` and `body` on `APIError`.
Retrieve an existing task rather than submitting a replacement generation just
to check its result.

## Fish voice models

`client.fish.model(title=..., voices=...)` creates a reusable voice from a single
publicly downloadable audio URL string, not an array or a multipart upload.
Prefer a direct URL ending in `.mp3` or `.wav`. Successful creation returns the
model object directly (HTTP 201); its `_id` can be used as `reference_id` in
`client.fish.generate`.

Created voices are stored publicly long-term and may be searched and used by
other users. Omit `visibility`: passing `private` or `unlist` does not make the
voice private. For temporary reference audio without creating a saved model,
use `client.fish.generate(text=..., references=[{"audio": audio_url, "text": transcript}])`.

`client.audio.list_fish_models(self_only=True, page_size=20, page_number=1)`
lists voices created and saved through this platform by the calling account,
including voices created with its other API tokens. This only filters the list;
it does not restrict public use. Results are paginated in reverse creation order;
`sort_by` supports `created_at` and `task_count`, and `author_id` can further
filter them. Do not combine `self_only=True` with `title_language`; that filter
is for the public library. Responses contain `total`, `items`, and `has_more`;
`has_more` is boolean for self queries and may be `None` for public-library
queries. `AsyncAceDataCloud` exposes the same methods with `await`.

## File uploads

`client.files.upload(file_bytes, filename="photo.jpg")` uses the management-plane
account token, not a generation API key. Use a separate client configured with
that token. Uploads return `file_url` and `mime`; use the returned URL rather than
constructing one. The platform assigns an `uploads/<uuid>` path and preserves a
safe filename extension. Supply a filename matching the actual content: MIME
inference from the filename does not convert the file. The default single-file
limit is 100 MB. The async client supports the same upload procedure.

## Multi-Provider Support

Image, video, and audio resources support a `provider` parameter to switch between services:

```python
# Video — default is 'sora'
client.video.generate(prompt="A cat playing piano", provider="kling")
client.video.generate(prompt="Ocean waves", provider="luma")

# Audio — default is 'suno'
client.audio.generate(prompt="A jazz song", provider="producer")
```

Available providers:

| Resource | Providers |
|----------|-----------|
| `client.images` | `nano-banana` (default), `flux`, `seedream` |
| `client.video` | `sora` (default), `luma`, `veo`, `kling`, `hailuo`, `seedance`, `wan`, `pika`, `pixverse` |
| `client.audio` | `suno` (default), `producer`, `fish` |

## Error Handling

```python
from acedatacloud import AceDataCloud, AuthenticationError, RateLimitError

client = AceDataCloud()
try:
    client.search.google(query="test")
except AuthenticationError:
    print("Invalid or expired token")
except RateLimitError:
    print("Too many requests, slow down")
```

## Configuration

```python
client = AceDataCloud(
    base_url="https://x402.acedata.cloud",  # API gateway (default)
    platform_base_url="https://platform.acedata.cloud",  # Management plane
    timeout=300.0,  # Request timeout in seconds
    max_retries=2,  # Retry count for transient errors
)
```

The token can also be set via the `ACEDATACLOUD_API_TOKEN` environment variable.

`client.platform.config.get()` returns `features` and `region`; the async client
uses the same method with `await`. `region` is the lowercase country/region code
detected from the request IP, or `None` when unknown. The endpoint accepts no
country/region override. Keep any user-selected display region in your own
application; it does not change server-side availability or security policies.
Feature keys may change; use safe defaults for missing keys and do not share
cached config across users.

## Paying with X402 Instead of a Bearer Token

The SDK supports a pluggable `payment_handler` that is invoked when the
API returns `402 Payment Required`. Any callable (or async callable)
that returns the required headers is accepted:

```python
from acedatacloud import AceDataCloud, PaymentHandlerContext, PaymentHandlerResult


def my_payment_handler(ctx: PaymentHandlerContext) -> PaymentHandlerResult:
    # ctx["accepts"] is the list of payment requirements returned by the server.
    # Your job: sign the preferred one and return the retry header.
    x_payment = sign_and_encode(ctx["accepts"])  # your implementation
    return {"headers": {"X-Payment": x_payment}}


client = AceDataCloud(payment_handler=my_payment_handler)

# Normal SDK calls — the handler is only invoked when the server returns 402.
result = client.openai.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hi"}],
)
```

The `AsyncAceDataCloud` client accepts either a synchronous or asynchronous
handler. For a ready-made signer, install `acedatacloud-x402` and pass its
handler directly:

```python
from acedatacloud import AceDataCloud
from acedatacloud_x402 import EVMAccountSigner, create_x402_payment_handler

client = AceDataCloud(
    payment_handler=create_x402_payment_handler(
        network="base",
        evm_signer=EVMAccountSigner.from_private_key("0x..."),
        prefer_scheme="upto",
    )
)
```

See [`AceDataCloud/X402Client`](https://github.com/AceDataCloud/X402Client) for
network setup details. Its TypeScript/Python signers also support Arbitrum One
(`network="arbitrum"` or `"eip155:42161"`) for `exact` payments with native USDC
(6 decimals), not bridged USDC. Availability is rolled out per network: only
select Arbitrum when the server's current `accepts` offers it. A configured
signer does not enable the network on the server. Use the returned payment
requirements and price rather than hard-coding an amount; the SDK forwards
`accepts` unchanged to the handler. The wallet must support and hold funds on
the target chain.

## License

MIT

### GPT Image 2.6 native GIF

GIF generation and editing are available for `gpt-image-2.6-flare`, its `:reverse`/`:official` variants, and all `gpt-image-2.6-sunburst` variants.  Use `output_format="gif"` in Python, `outputFormat: "gif"` in TypeScript, or `OutputFormat: "gif"` in Go. Frame controls are `frame_count`/`frame_duration_ms` (Python), `frameCount`/`frameDurationMs` (TypeScript), and `FrameCount`/`FrameDurationMS` (Go).

GIF defaults to a 512x512 preview, 9 frames and 200 ms per frame; actual dimensions may be adjusted by the model. The static 4K presets (`3840x2160`, `2160x3840`) remain supported for PNG/JPEG/WebP generation and editing on all 2.6 variants. GIF has separate size/frame constraints.

GPT Image 2.6 supports `complexity="low"|"medium"|"high"` (omitted: model default high). Static edits accept `markup`: a PNG with transparent pixels, matching the first reference after orientation, up to 16,777,216 pixels per image and 40MB for the annotation. JSON accepts an HTTPS URL, PNG data URL or an object containing only `image_url`; multipart accepts an annotation file. Do not combine markup with mask, GIF or prompt_rewriter. GIF frame count is 2–16; frame duration is 20–655350ms, rounded to 10ms. GIF rejects masks, custom compression and partial streaming. Pricing is unchanged.


## ACE Music

For enabled MIDI, image and video references, use `client.acemusic.upload_asset`, `get_asset` and `list_assets`. Import a public HTTPS URL with its type, save the original task ID and use the completed task’s `response.data.id` and `response.data.type` as `asset_id` and `asset_type` for a v1.1 idea generation. Import and generation are separately priced. Asset details and paginated history are free and synchronous.

The ACE Music provider exposes idea/custom song generation and a separately priced
lyrics assistant. Models are `acemusic-v1.1` (default) and `acemusic-v1`; generation
uses `custom=false, prompt=...` or `custom=true, lyric=..., style=..., title=...`.
A task targets two MP3 candidates. Preserve the original task ID for polling;
partial failure is terminal and does not become full success because one audio URL
exists. ACE Music generation/lyrics submissions are not automatically retried after
network or server errors. Reconcile a lost submission before creating a replacement.
Package publication and API deployment are release prerequisites.

The ACE Music provider also has a typed `tasks`/`Tasks` method for retrieve,
retrieve_batch and list. History accepts type (`audios`/`lyrics`), creation-time
bounds, and either page/page_size or limit/offset. Do not mix pagination shapes;
unset page fields remain omitted so offset queries stay valid.
