# AceDataCloud TypeScript SDK

Official TypeScript/Node.js client for the [AceDataCloud API](https://platform.acedata.cloud?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen).

Requires Node.js 18+ (uses native `fetch`).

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
npm install @acedatacloud/sdk
```

## Quick Start

```typescript
import { AceDataCloud } from '@acedatacloud/sdk';

const client = new AceDataCloud({ apiToken: 'YOUR_API_TOKEN', baseURL: 'https://api.acedata.cloud' });
const response = await client.openai.chat.completions.create({
  model: 'gpt-5.5',
  messages: [{ role: 'user', content: 'Hello!' }],
});
console.log(response);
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
are not the entire catalog. Pass `stream: true` and iterate the returned async
generator for streaming. Existing `client.openai` methods keep their original
routes. Calls use your application balance according to current pricing.

## Streaming

```typescript
const stream = await client.openai.chat.completions.create({
  model: 'gpt-4o',
  messages: [{ role: 'user', content: 'Tell me a story' }],
  stream: true,
});

for await (const chunk of stream) {
  process.stdout.write(chunk.choices?.[0]?.delta?.content ?? '');
}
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
`action: 'chat'` to generate an answer; both `model` and `question` are required
and the selected model's pricing applies. Save a conversation before managing it:

```typescript
const conversation = await client.aichat.create({ model: 'gpt-5.5', question: 'Hello!', stateful: true });
console.log(conversation.answer);
const saved = await client.aichat.create({ action: 'retrieve', id: conversation.id as string });
console.log(saved.messages);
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
These v1 actions do not include v2's `share`/`unshare`. See the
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

Pass these public IDs to `client.openai.chat.completions.create({ model, messages })`;
use `stream: true` for streaming. The SDK passes model-specific fields through
without rewriting model IDs or enforcing a catalog.

- `gpt-6.1-terra`: supports text/image input, streaming, function tools, and
  structured output. Use `reasoning_effort: 'low'` initially; supported levels are
  `low`, `medium`, `high`, `xhigh`, and `max`, not `none` or `minimal`. Responses uses
  `reasoning: { effort: 'low' }` instead. Inputs over 272,000 tokens use long-context
  pricing; consult current prices and reported usage.
- `claude-opus-5-5`: supports text and streaming Chat Completions with `n: 1`.
  Omit `temperature` and `top_p` to use model defaults; do not set temperature below
  1 or a non-default top-p. Use `tool_choice: 'auto'`, not forced tools. For native
  thinking blocks, signatures, and native tool semantics, use `client.chat.messages`.
- `gemini-4-neon` supports Chat Completions, streaming and function calling.
  Reserve output tokens for both reasoning and the final reply.
- `gemini-4-argon`: supports text and streaming Chat Completions. Thinking can
  consume output budget; Google recommends at least `max_tokens: 32768` for ordinary
  tasks. This does not expose Interactions background long-output functionality.
- `kimi-k3.1-pro`: always reasons; pass `reasoning_effort: 'low'`, `'high'`, or `'max'`.
  Do not disable reasoning. Keep the full assistant message, including
  `reasoning_content` and `tool_calls`, in multi-turn and tool-call history.
  The existing `kimi-k3` alias remains available; use `reasoning_effort: 'max'` for it.

Check current account access and prices before calling. A model's advertised
context size does not guarantee the platform's per-request limit.

## Gemini and GPT-6.2 / GPT-6.3 protocols

The unified Chat Completions, Responses and Messages methods accept
`gemini-3.8-flash`, `gemini-4-argon`, `gemini-4-carbon`, `gemini-4-hydrogen`,
`gemini-4-neon`, `gpt-6.3-astra`, `gpt-6.2-astra` and `gpt-6.2-sol` without rewriting their IDs.
Account access and current model prices still apply.

For Gemini Responses, omit `store` or set `store: false`, omit
`previous_response_id`, and keep conversation history in `input`. The client must
execute function tools, retain the previous input and complete output items, and
append `function_call_output` with the matching `call_id`. Read ordinary text from
`output` message items' `output_text` blocks, or streaming text from
`response.output_text.delta` events. See the
[Responses guide](https://platform.acedata.cloud/documents/openai-responses?lang=en).

For GPT-6.2 and GPT-6.3 Astra, start with `reasoning_effort: 'low'` in Chat Completions or
`reasoning: { effort: 'low' }` in Responses. Supported levels are `low`, `medium`,
`high`, `xhigh` and `max`, not `none` or `minimal`. Inputs over 272,000 tokens use
long-context pricing; the advertised context size does not override request limits.

## Native Claude Messages

`claude-sonnet-5-5` also supports `client.chat.completions.create(...)` at
`/v1/chat/completions`, including streaming. Use `baseURL: 'https://api.acedata.cloud'`
and an application API key. Read Chat Completions text from
`response.choices[0].message.content`; use Messages for native thinking blocks,
signatures and tool semantics. See the
[Chat Completions guide](https://platform.acedata.cloud/documents/claude-chat-completions?lang=en)
and [Messages guide](https://platform.acedata.cloud/documents/claude-messages?lang=en).

For structured output, pass
`output_config: { format: { type: 'json_schema', schema: yourSchema } }` to
`client.chat.messages.create(...)`. Read the generated JSON from Messages `content`
text blocks; this does not change the response envelope or increase `maxTokens`.

Thinking and output configuration are passed through without SDK model-specific
enum or combination checks. The selected model determines which values it accepts.
For the beta `display: 'updates'` mode, set the required header on a dedicated
client (client headers apply to every request):

```typescript
const claude = new AceDataCloud({
  apiToken: 'your-token',
  headers: { 'anthropic-beta': 'thinking-display-updates-2026-08-18' },
});

const response = await claude.chat.messages.create({
  model: 'claude-sonnet-5-5',
  messages: [{ role: 'user', content: 'Explain this code.' }],
  thinking: { type: 'adaptive', display: 'updates' },
  output_config: { effort: 'high' },
});
```

Streaming and `claude.chat.messages.countTokens(...)` also preserve thinking
configuration. Parameter pass-through does not guarantee model support; API errors
are returned through the SDK's normal error handling.

### Claude Fable 5.2

Use the exact model ID `claude-fable-5-2`. Native Messages preserves thinking and
tool content blocks. Omit `temperature`, `top_p` and `top_k`; adaptive thinking is
always enabled, and the output budget covers thinking plus the final answer.
For tools, use `tool_choice: { type: 'auto' }`, not `any` or a forced tool.
Fable 5.1 and Fable 5 remain separate model IDs; upgrade by changing `model` explicitly.
Count Tokens and Responses are not published for this model. Consult the
[current model page](https://platform.acedata.cloud/models/claude-fable-5-2?m=chat)
for account availability and package-dependent prices; model discovery alone does
not guarantee a successful generation.

```typescript
const fable = new AceDataCloud({
  apiToken: 'your-token',
  baseURL: 'https://api.acedata.cloud',
});
const response = await fable.chat.messages.create({
  model: 'claude-fable-5-2',
  messages: [{ role: 'user', content: 'Explain this code.' }],
  maxTokens: 4096,
  output_config: { effort: 'high' },
});
```

## OpenAI Embeddings

```typescript
const embeddings = await client.openai.embeddings.create({
  model: 'text-embedding-3-small',
  input: 'The food was delicious and the waiter...',
});
```

Supported models are `text-embedding-3-small` and `text-embedding-3-large`.
When migrating an existing index,
regenerate its vectors and rebuild the index; do not mix old and new model vectors.

## Image Generation (with Task Polling)

```typescript
// Default provider (nano-banana)
const task = await client.images.generate({ prompt: 'A sunset over mountains' });
const result = await task.wait();
console.log(result.image_url);

// Use a specific provider
const fluxTask = await client.images.generate({
  prompt: 'A sunset over mountains',
  provider: 'flux',
});
```

### Nano Banana 3

The native `client.nanobanana.generate` also accepts `model: 'nano-banana-3'`
for generation and reference-image editing at 1K, 2K, 4K, or 8K. Only
Nano Banana 3 supports `resolution: '8K'`; it has no `:official` variant.
Use `aspectRatio` for the frame: the expanded choices are
`21:9`, `5:4`, `4:5`, `1:4`, `4:1`, `1:8`, and `8:1`; support depends on the
model, and Nano Banana 3 supports the four long ratios. For square images,
1K / 2K / 4K / 8K produce 1024 / 2048 / 4096 / 8192 pixel sides.

Nano Banana 3 costs 0.28 Credits per successful image at 1K or 2K,
0.44 Credits at 4K, and 0.71 Credits at 8K. `count` requests 1–4 images (default 1); settlement uses
successful outputs, not the requested count. See the
[English Nano Banana guide](https://platform.acedata.cloud/documents/nano-banana-images-integration?lang=en)
and [current pricing](https://platform.acedata.cloud/services/nano-banana?tab=pricing).
For Gemini's native format instead, use `client.gemini.generateContent` with
`model: 'gemini-nano-banana-3'`; see the [Gemini API reference](https://platform.acedata.cloud/documents/gemini-generate-content-api?lang=en).
Use your [General application API key](#get-your-ace-data-cloud-api-key), not an account token;
see the [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en).

The returned handle polls `/nano-banana/tasks` for the original task ID.
After `await task.wait()`, `task.urls()` exposes completed `data[].image_url` values.

Only Nano Banana 3 accepts `background: 'auto'`, `'opaque'`, or `'transparent'`;
transparent output is a PNG with an Alpha channel. For reference-image layer
splitting, call the native method with `action: 'edit'`, `model: 'nano-banana-3'`,
your `imageUrls` and `prompt`, `layers: true`, and `count: 1`. Omit `background`
or use `'auto'` or `'opaque'`, not `'transparent'`. Wait on that same handle;
read `response.data` in the returned task state and composite its `image_url`
values in ascending `z_index` order. Index 0 is the opaque base with occluded
areas filled in; later PNGs are transparent foregrounds sharing the same canvas.
One successful layer set is billed once at the selected resolution, not per layer.
Unspecified `layers` is omitted; explicit `false` is preserved.

### Nano Banana 2.1

For edits on every Nano Banana model, omit `aspectRatio` to let the model use
the reference image's frame. `resolution` independently selects the resolution
tier; exact pixel dimensions depend on the model. Explicit `aspectRatio: 'auto'`
selects the closest supported preset when the prompt specifies a ratio,
orientation or layout; otherwise edits use the reference-image frame strategy
and generation uses the default frame. A prompt asking only for higher clarity
or 2K also uses the reference-image strategy. Set a specific ratio for a fixed frame.

Select `model: 'nano-banana-2.1'` explicitly for generation or editing at
1K, 2K, or 4K. Omitting `model` still uses `nano-banana`; there is no
`nano-banana-2.1:official` variant.

```typescript
const task = await client.nanobanana.generate({
  action: 'generate',
  model: 'nano-banana-2.1',
  prompt: 'A blue ceramic vase on a cream background',
  resolution: '2K',
  aspectRatio: '1:1',
});
await task.wait();
const imageUrls = task.urls();

const editTask = await client.nanobanana.generate({
  action: 'edit',
  model: 'nano-banana-2.1',
  prompt: 'Change the vase to green; preserve the background',
  imageUrls,
  resolution: '4K',
});
await editTask.wait();
```

The public model ID also works with `client.openai.images.generate(...)` and
`client.openai.images.edit(...)`; those use the OpenAI-compatible fields
(`image` for editing) and return response objects, not task handles.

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

Both 2.6 models use the existing raster parameters: `outputFormat` is `png`,
`jpeg`, or `webp` (plus GIF for GPT Image 2.6; SVG is not supported), and `size` is `auto` or `WIDTHxHEIGHT`.
Explicit dimensions must be multiples of 16, with a longest side of at most
3840, 655,360–8,294,400 total pixels, and an aspect ratio of at most 3:1.
Pass image URLs in the JSON options or pass `FormData` to upload local files.
Add each reference file under `image` and an optional file under `mask`.

```typescript
import { readFile } from 'node:fs/promises';

const form = new FormData();
form.set('prompt', 'Add a hat');
form.set('model', 'gpt-image-2.6-flare');
const image = new Uint8Array(await readFile('reference.png'));
form.append('image', new Blob([image], { type: 'image/png' }), 'reference.png');
const result = await client.openai.images.edit(form);
```

## Maestro Video Production

Use the provider client to request one finished video in one language:

```typescript
const task = await client.maestro.generate({
  prompt: 'Explain vector databases to beginners in 20 seconds',
  langs: ['en'],
  aspect: '9:16',
  duration: 20,
  scenario: 'narrated',
});
const result = await task.wait();
```

`langs` defaults to `['zh-cn']` and must contain exactly one language; create
separate tasks for other languages. The completed result contains one video in
`response.data.variants`. To revise a video, use `action: 'remix'`, `'edit'`, or
`'extend'` with `refTaskId: task.id`.

There is no quality tier: all videos use 1080p/30fps and target durations of
5–300 seconds. Successful tasks cost **0.7 Credits per actual delivered second**,
with integer billed seconds capped at the requested duration (falling back to
that duration if it cannot be read). All scenarios, actions, and languages have
the same rate; failed tasks and `/maestro/tasks` polling are free.

`style` accepts a freeform visual hint as well as named presets. `voice` accepts
named voice presets or a 32-character hexadecimal voice `reference_id`; pass it unchanged.

## Producer action-specific inputs

`await client.producer.generate({ action: 'generate', prompt: 'A jazz song' })`
uses inspiration mode (`custom: false` by default). For custom vocals, set
`custom: true` and provide `lyric`; for custom instrumental music, set
`custom: true, instrumental: true` without inventing lyrics or a prompt.
Extensions require `audioId`, positive `continueAt` (seconds, including fractions),
and `lyric` unless instrumental. Covers, variations, section replacement,
vocal/instrument swaps, and stems require the source `audioId`. `lyric` and `prompt`
are no longer required for every action; generation still returns a task handle.

## WebExtrator navigation and cache

`client.webextrator.extract(...)` and `.render(...)` accept `cookies`,
`bypassCache`, and `cacheTtlSeconds`, mapped to the API's snake_case cache fields.
Each cookie requires `name`, `value`, and `domain`; optional fields are `path`,
`expires` (Unix seconds), `httpOnly`, `secure`, and `sameSite` (`Strict`, `Lax`,
or `None`). Keep cookie values out of logs and Git.

The server defaults `waitUntil` to `load`, navigation `timeout` to 30 seconds,
and cache TTL to 3600 seconds. `timeout` must be a positive integer; `delay` and
`cacheTtlSeconds` must be nonnegative integers. `bypassCache: true` skips cache
reads but can still cache the fresh result; `cacheTtlSeconds: 0` disables caching
that result. Omitted options remain omitted.

## Kling reference-video billing

Pass `videoList: [{ videoUrl: referenceUrl, referType: 'feature' }]`
to `client.kling.generate` with `model: 'kling-o1'` or `'kling-v3-omni'`.
Reference videos use a separate billing tier: **1.202 Credits/second** in `std`
mode and **1.602 Credits/second** in `pro` mode. For a 5-second O1 result,
`std` / `pro` cost **4.005 / 5.340 Credits** without a reference video, or
**6.010 / 8.010 Credits** with one.

`referType: 'base'` (the default) edits may follow the reference video's length;
billing uses the actual output duration rounded to the nearest integer second.
`referType: 'feature'` uses the requested `duration`. Read
`response.usage.reference_video_seconds` for the final billed seconds;
the request-time estimate can differ from the final charge. This is response
usage, not a request parameter. Image references and first/last frames alone do
not trigger reference-video billing. Do not combine `videoList` with
`generateAudio: true`.

## Suno music processing

For new songs and Studio projects, choose `chirp-v6.1` for standard creation or
`chirp-v6.1-wild` for variation in style and instrumentation. The V6 models
`chirp-v6`, `chirp-v6-wild` and `chirp-v6-mini` are also available. If omitted for song generation, the server defaults to
`chirp-v6`; the SDK leaves the field unset. Existing model IDs remain accepted
at their original rates. Check [current Suno pricing](https://platform.acedata.cloud/services/suno?tab=pricing)
and the [song guide](https://platform.acedata.cloud/documents/suno-audios-integration?lang=en).

For `action: 'remaster'`, omit `model` and pass the source `audioId`.
`variationCategory` accepts `subtle`, `normal` (server default), or `high`.
Remaster results may omit `model`; read the actual result rather than assuming
V6 was used. Keep the original task ID for queries after a timeout.

### Replace a section

Use the completed song's `data[].id`, not the task ID. Listen to the source and
use `await client.suno.timing({ audioId })` to choose a complete phrase; replace
the example ID and 30–50 second interval with your own. Supply only the local
new lyrics, preferably the same text in `lyric` and `prompt`, not the whole song.

```typescript
const localLyrics = 'Evening winds along the quiet lane\nCarry our story home again';
const task = await client.suno.generate({
  action: 'replace_section',
  audioId: 'YOUR_COMPLETED_AUDIO_ID',
  model: 'chirp-v6',
  lyric: localLyrics,
  prompt: localLyrics,
  replaceSectionStart: 30.0,
  replaceSectionEnd: 50.0,
  replaceSectionResultMode: 'full_song',
});
const result = await task.wait();
const songs = (result.response as Record<string, unknown>).data;
```

Omitting `replaceSectionResultMode` uses the server's `full_song` default:
two complete songs, with no further `concat`. Listen to both results and check
`audio_url`, `duration`, new words and transitions. Success does not guarantee
word-for-word lyrics or the original duration; the `duration` request field
cannot lock a replacement's length. Returned `lyric` is metadata, not a
transcription, and may be empty if source lyric timing is unavailable.

For another edit, use the selected complete song's `id` and recheck its timing;
do not reuse old coordinates or send its whole returned lyric as local input.
For manual selection, request `replaceSectionResultMode: 'candidates'`, then
call `await client.suno.generate({ action: 'concat', audioId: selectedCandidateId })`
and wait for the complete song. Candidates are unstitched clips, possibly with
context. If results still sing old words or grow too long, check the source,
interval and local lyrics, then the other result; more polling cannot change
completed audio. Keep the task ID, source ID, request and result audio for support.

### Processing charges

Standard successful-request charges are **0.56 Credits** for `action: 'stems'`
(vocals and accompaniment together count once), **0.08 Credits** for
`client.suno.lyrics(...)` (multiple candidates still count once), and **0.15 Credits**
for `client.suno.voices(...)`. Failed requests are not charged; applicable discounts
follow the actual bill. `all_stems`, `extract_stem` and other actions have their own
prices, not the `stems` rate.

`await client.suno.persona({ name, audioId })` creates a singer style with
`POST /suno/persona`; creation still follows the endpoint's pricing rules.
Listing with `GET /suno/persona` and deleting with `DELETE /suno/persona` are
free and require no extra billing-bypass header. Normal API authentication
still applies. The SDK currently provides only the creation helper; listing
and deletion require direct HTTP requests, not calls to `.persona(...)`.

For a private voice created by `client.suno.voices(...)`, upload the original
song with `await client.suno.upload({ audioUrl: sourceUrl, personaId })`.
This field is supported only for standard uploads (the default), not
`mode: 'enhanced'`. After upload succeeds, use the returned `data.audio_id` as
`audioId` and the same `personaId` in
`await client.suno.generate({ action: 'upload_cover', audioId, personaId })`.
Do not reuse a song ID uploaded without that voice association. Voice creation,
upload, and cover must use the same service channel. `vocalGender` is not
required and cannot replace `personaId`.

Before a cover or extension, optionally call
`await client.suno.availability({ audioId })`. Use the song's `audio_id` from a
completed task, not its `task_id`. This is a synchronous API-token-authenticated
check, currently without a Credits charge; it returns the response object
directly, not a task handle to poll. To check a persona instead, call
`await client.suno.availability({ personaId })` with the original application and
caller identity on a route supporting persona checks. Send exactly one ID.
`data.available` may be `false` for a verified private cloned voice whose
associated account is offline; check again later. `true` is positive evidence,
not a guarantee of later generation success. An inconclusive check returns an
error, including `503 availability_unknown`; never convert an error into `false`.
Preserve the error code and trace ID.

Suno requests are automatically retried, within `maxRetries`, only when the
response contains the literal boolean `error.retryable: true`. False, omission,
a network failure or a timeout does not permit automatic resubmission. Recover
an uncertain submission by querying its original `task_id`, not creating a new
song. See the [Suno guide](https://platform.acedata.cloud/documents/suno-audios?lang=en).

Use `client.suno.generate({ custom: true, lyric, style, negativeTags })` for
custom-mode music. `negativeTags` describes styles or genres to exclude; there
is currently no fixed character limit, but overly long input may still fail,
so keep it concise. The SDK sends it as `negative_tags` without truncation.

A downloadable audio file does not guarantee that its `audio_id` remains usable
for covers, extensions or stem separation. If processing returns
`suno_processing_unavailable`, keep the original `task_id` (the task handle's
`id`, when available) and the error's `traceId` for support. The related codes
`suno_model_unavailable` and `suno_processing_failed` mean the selected model is
unavailable for that operation or processing returned no audio, respectively.
Suno can also return `api_error` with the message
`the account may have been offline`; this is a server error, not an SDK
authentication error.
These HTTP 500 errors retain their `code`, `traceId` and `body` on `APIError`.
Retrieve an existing task rather than submitting a replacement generation just
to check its result.

## Fish voice models

`client.fish.model({ title, voices: audioUrl })` creates a reusable voice from a
single publicly downloadable audio URL string, not an array or a multipart
upload. Prefer a direct URL ending in `.mp3` or `.wav`. Successful creation
returns the model object directly (HTTP 201); its `_id` can be used as
`referenceId` in `client.fish.generate`.

Created voices are stored publicly long-term and may be searched and used by
other users. Omit `visibility`: passing `private` or `unlist` does not make the
voice private. For temporary reference audio without creating a saved model,
use `client.fish.generate({ text, references: [{ audio: audioUrl, text: transcript }] })`.

`client.audio.listFishModels({ selfOnly: true, pageSize: 20, pageNumber: 1 })`
lists voices created and saved through this platform by the calling account,
including voices created with its other API tokens. This only filters the list;
it does not restrict public use. Results are paginated in reverse creation order;
`sortBy` supports `created_at` and `task_count`, and `authorId` can further filter
them. Do not combine `selfOnly: true` with `titleLanguage`; that filter is for
the public library. Responses contain `total`, `items`, and `has_more`;
`has_more` is boolean for self queries and may be `null` for public-library queries.

## File uploads

`client.files.upload(fileBytes, { filename: 'photo.jpg' })` uses the
management-plane account token, not a generation API key. Use a separate client
configured with that token. Uploads return `file_url` and `mime`; use the returned
URL rather than constructing one. The platform assigns an `uploads/<uuid>` path
and preserves a safe filename extension. Supply a filename matching the actual
content: MIME inference from the filename does not convert the file. The default
single-file limit is 100 MB.

## Multi-Provider Support

Image, video, and audio resources support a `provider` parameter to switch between services:

```typescript
// Video — default is 'sora'
await client.video.generate({ prompt: 'A cat playing piano', provider: 'kling' });
await client.video.generate({ prompt: 'Ocean waves', provider: 'luma' });

// Audio — default is 'suno'
await client.audio.generate({ prompt: 'A jazz song', provider: 'producer' });
```

Available providers:

| Resource | Providers |
|----------|-----------|
| `client.images` | `nano-banana` (default), `flux`, `seedream` |
| `client.video` | `sora` (default), `luma`, `veo`, `kling`, `hailuo`, `seedance`, `wan`, `pika`, `pixverse` |
| `client.audio` | `suno` (default), `producer`, `fish` |

## Error Handling

```typescript
import { AceDataCloud, AuthenticationError, RateLimitError } from '@acedatacloud/sdk';

const client = new AceDataCloud({ apiToken: 'your-token' });
try {
  await client.search.google({ query: 'test' });
} catch (err) {
  if (err instanceof AuthenticationError) {
    console.error('Invalid or expired token');
  } else if (err instanceof RateLimitError) {
    console.error('Too many requests');
  }
}
```

## Configuration

```typescript
const client = new AceDataCloud({
  apiToken: 'your-token',
  baseURL: 'https://x402.acedata.cloud',
  platformBaseURL: 'https://platform.acedata.cloud',
  timeout: 300000,    // ms
  maxRetries: 2,
});
```

The token can also be set via the `ACEDATACLOUD_API_TOKEN` environment variable.

`await client.platform.config.get()` returns `features` and `region`. `region`
is the lowercase country/region code detected from the request IP, or `null`
when unknown. The endpoint accepts no country/region override. Keep any
user-selected display region in your own application; it does not change
server-side availability or security policies. Feature keys may change; use
safe defaults for missing keys and do not share cached config across users.

## Paying with X402 Instead of a Bearer Token

The SDK supports a pluggable `paymentHandler` that is invoked when the
API returns `402 Payment Required`. Combine it with
[`@acedatacloud/x402-client`](https://github.com/AceDataCloud/X402Client)
to pay for requests on-chain (Base, Solana) instead of using a
Bearer token:

```bash
npm install @acedatacloud/sdk @acedatacloud/x402-client
```

```typescript
import { AceDataCloud } from '@acedatacloud/sdk';
import { createX402PaymentHandler } from '@acedatacloud/x402-client';

const client = new AceDataCloud({
  // No apiToken needed — the x402 handler pays per request.
  paymentHandler: createX402PaymentHandler({
    network: 'base',               // or 'solana'
    evmProvider: window.ethereum,
    evmAddress: '0xYourAddress...',
  }),
});

const result = await client.openai.chat.completions.create({
  model: 'gpt-4o-mini',
  messages: [{ role: 'user', content: 'Say hi in 3 words' }],
  max_tokens: 10,
});
```

On each API call, the SDK first sends the request unauthenticated. If
the server replies with `402`, the SDK passes the `accepts` list to
the handler, which signs and returns an `X-Payment` header. The SDK
retries the request once with that header. Everything else — task
polling, streaming, retries, error mapping — keeps working exactly the
same.

You can still pass a Bearer token alongside the handler if you want a
mixed mode (some endpoints via subscription, others via x402) — the
SDK only invokes the handler when it actually sees a `402`.

The companion TypeScript/Python signers also support Arbitrum One
(`network: 'arbitrum'` or `'eip155:42161'`) for `exact` payments with native USDC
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

For enabled MIDI, image and video references, use `client.acemusic.uploadAsset`, `getAsset` and `listAssets`. Import a public HTTPS URL with its type, save the original task ID and use the completed task’s `response.data.id` and `response.data.type` as `assetId` and `assetType` for a v1.1 idea generation. Import and generation are separately priced. Asset details and paginated history are free and synchronous.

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

The package root exports the ACE Music provider and its request types:

```typescript
import { AceDataCloud, type AcemusicGenerateOptions } from '@acedatacloud/sdk';

const client = new AceDataCloud({ apiToken: process.env.ACEDATACLOUD_API_TOKEN });
const request: AcemusicGenerateOptions = {
  action: 'cover', audioId: 'owned-platform-audio-id',
  lyric: '[Verse] Your lyrics', style: 'acoustic pop', audioInfluence: 60,
};
const task = await client.acemusic.generate(request);
```
