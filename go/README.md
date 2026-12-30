# AceDataCloud Go SDK

Official Go client for the [AceDataCloud API](https://platform.acedata.cloud?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen).

## Get your Ace Data Cloud API key

1. Open [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen). Sign in, or register an account first.
2. Find the **General Application** card. If the card shows **Create API Key**, select it to create your first key. A general key can use the services available to your account. Each dedicated application key is scoped to its service. Check the required service/model access and [current pricing](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen).
3. Use your saved application key or choose **Manage Keys → Create**. Protected keys are shown only once. Save the raw value privately when issued. A masked preview cannot authenticate requests. Pass only the raw value to the SDK, without spaces, quotation marks or `Bearer `. Confirm the application balance can cover the request; any trial allowance is whatever your account displays. A `platform-...` account token cannot replace this generation key.

![Copy the General application API key](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

See the [detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en) for permissions, limits and expiration.

Save the key in the client's credential store or the environment variable shown below. Never put it in a prompt, shared workflow, screenshot, or Git commit. If authentication fails, check the full copied value, application/service access, expiration, usage limit, and balance before creating another key.

Use this application key for API requests. SDK account-management methods require the separate credential described in their management documentation; do not interchange it with the API key. The optional x402 payment flow below is a separate way to pay for supported requests.

## Install

```bash
go get github.com/AceDataCloud/SDK/go@latest
```

## Quick start

```go
package main

import (
    "context"
    "fmt"

    acedatacloud "github.com/AceDataCloud/SDK/go"
)

func main() {
    client, err := acedatacloud.NewClient(
        acedatacloud.WithAPIToken("YOUR_API_TOKEN"),
        acedatacloud.WithBaseURL("https://api.acedata.cloud"),
    )
    if err != nil { panic(err) }

    resp, err := client.OpenAI().Chat().Completions().Create(context.Background(),
        acedatacloud.ChatCompletionRequest{
            Model: "gpt-5.5",
            Messages: []map[string]any{
                {"role": "user", "content": "Hello!"},
            },
        })
    if err != nil { panic(err) }
    fmt.Printf("%+v\n", resp)
}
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

If you omit `WithAPIToken`, the SDK reads `ACEDATACLOUD_API_TOKEN` from the
environment. If that is also empty, you must supply a `PaymentHandler`
(typically from `x402-client`).

## Unified chat protocols

| Method | Protocol |
| --- | --- |
| `client.Chat().Completions().Create(...)` | `/v1/chat/completions` |
| `client.Responses().Create(...)` | `/v1/responses` |
| `client.Chat().Messages().Create(...)` | `/v1/messages` |

Each namespace also has `CreateStream`. Authentication uses the configured Bearer
token; explicit model IDs are preserved without fallback. Choose a protocol
published for your model; a single API's suggestions are not the entire catalog.
Existing `client.OpenAI()` methods keep their current routes. Calls use your
application balance according to current pricing. The Go client mirrors the
[Python](../python) and [TypeScript](../typescript) resource design, with functional
options, task handles and a pluggable x402 payment handler.

Use `client.AiChat().Create(ctx, AiChatRequest{Model: "gpt-4.1", Question: "Hello"})`
for the JSON conversation API at `/aichat/conversations`. Pass the original
conversation ID for a follow-up, or select `retrieve`, `retrieve_batch`,
`update`, or `delete` through `AiChatRequest.Action`.

For `AiChat()` and the Alpha `AiChatV2()` resource, configure an application token and
`acedatacloud.WithBaseURL("https://api.acedata.cloud")`. `AiChatV2().Create` sends a JSON
conversation action and `AiChatV2().CreateStream` streams the conversation events.

## WebExtrator

`client.WebExtrator().Extract` returns structured content from a page. Use
`client.WebExtrator().Render` when you need the rendered HTML and text. Both methods
accept typed requests and return a `TaskHandle`. The server defaults to synchronous
execution. Set `WebExtratorOptions.Async` to a pointer to `true` to request asynchronous
execution, or supply a callback URL. `Wait` uses the original task ID for an asynchronous
job and returns an already available result immediately for a synchronous response.
Read the payload in `result["response"]`. [Public OpenAPI](https://docs.acedata.cloud/openapi/webextrator.json)

## Streaming

```go
chunks, errs := client.OpenAI().Chat().Completions().CreateStream(ctx,
    acedatacloud.ChatCompletionRequest{
        Model: "gpt-4o-mini",
        Messages: []map[string]any{{"role": "user", "content": "hi"}},
    })
for chunk := range chunks {
    fmt.Printf("%v\n", chunk)
}
if err := <-errs; err != nil { panic(err) }
```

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

Pass these public IDs in `ChatCompletionRequest.Model` to
`client.OpenAI().Chat().Completions().Create` or `CreateStream`. Put model-specific
fields in `ChatCompletionRequest.Extra`; the SDK does not rewrite IDs or enforce a catalog.

- `gpt-6.1-terra`: supports text/image input, streaming, function tools, and
  structured output. Start with `Extra: map[string]any{"reasoning_effort": "low"}`;
  supported levels are `low`, `medium`, `high`, `xhigh`, and `max`, not `none` or
  `minimal`. Responses uses `Extra["reasoning"] = map[string]any{"effort": "low"}`.
  Inputs over 272,000 tokens use long-context pricing; consult current prices and usage.
- `claude-opus-5-5`: supports text and streaming Chat Completions with `"n": 1`.
  Leave `Temperature` and `TopP` nil to use model defaults; do not set temperature
  below 1 or a non-default top-p. Use `"tool_choice": "auto"`, not forced tools.
  For native thinking blocks, signatures, and native tool semantics, use `client.Chat().Messages()`.
- `gemini-4-neon` supports Chat Completions, streaming and function calling.
  Reserve output tokens for both reasoning and the final reply.
- `gemini-4-argon`: supports text and streaming Chat Completions. Thinking can
  consume output budget; Google recommends at least `MaxTokens: 32768` for ordinary
  tasks. This does not expose Interactions background long-output functionality.
- `kimi-k3.1-pro`: always reasons; pass `"reasoning_effort": "low"`, `"high"`, or `"max"`.
  Do not disable reasoning. Keep the full assistant message, including
  `reasoning_content` and `tool_calls`, in multi-turn and tool-call history.
  The existing `kimi-k3` alias remains available; use `"reasoning_effort": "max"` for it.

Check current account access and prices before calling. A model's advertised
context size does not guarantee the platform's per-request limit.

## Gemini and GPT-6.2 / GPT-6.3 protocols

The unified Chat Completions, Responses and Messages methods accept
`gemini-3.8-flash`, `gemini-4-argon`, `gemini-4-carbon`, `gemini-4-hydrogen`,
`gemini-4-neon`, `gpt-6.3-astra`, `gpt-6.2-astra` and `gpt-6.2-sol` without rewriting their IDs.
Account access and current model prices still apply.

For Gemini Responses, omit `store` or set `ResponsesRequest.Extra["store"]` to
`false`, omit `previous_response_id`, and keep conversation history in `Input`.
The client must execute function tools, retain the previous input and complete
output items, and append `function_call_output` with the matching `call_id`. Read
ordinary text from `output` message items' `output_text` blocks, or streaming text
from `response.output_text.delta` events. See the
[Responses guide](https://platform.acedata.cloud/documents/openai-responses?lang=en).

For GPT-6.2 and GPT-6.3 Astra, start with `Extra: map[string]any{"reasoning_effort": "low"}` in Chat
Completions or `Extra: map[string]any{"reasoning": map[string]any{"effort": "low"}}`
in Responses. Supported levels are `low`, `medium`, `high`, `xhigh` and `max`, not
`none` or `minimal`. Inputs over 272,000 tokens use long-context pricing; the
advertised context size does not override request limits.

## Native Claude Messages

`claude-sonnet-5-5` also supports `client.Chat().Completions().Create(...)` and
`CreateStream(...)` at `/v1/chat/completions`. Use
`WithBaseURL("https://api.acedata.cloud")` and an application API key. The returned
map contains Chat Completions `choices[].message.content`; use Messages for native
thinking blocks, signatures and tool semantics. See the
[Chat Completions guide](https://platform.acedata.cloud/documents/claude-chat-completions?lang=en)
and [Messages guide](https://platform.acedata.cloud/documents/claude-messages?lang=en).

For structured output, set `MessagesRequest.Extra["output_config"]` to
`map[string]any{"format": map[string]any{"type": "json_schema", "schema": yourSchema}}`.
Read the generated JSON from Messages `content` text blocks; this does not change
the response envelope or increase `MaxTokens`.

Use `MessagesRequest.Extra` for thinking and output configuration. These fields
are passed through without SDK model-specific enum or combination checks; the
selected model determines which values it accepts. For the beta `display: "updates"`
mode, set the required header on a dedicated client (headers apply to every request):

```go
client, err := acedatacloud.NewClient(
    acedatacloud.WithAPIToken("<token>"),
    acedatacloud.WithHeaders(map[string]string{
        "anthropic-beta": "thinking-display-updates-2026-08-18",
    }),
)
if err != nil { panic(err) }

response, err := client.Chat().Messages().Create(ctx, acedatacloud.MessagesRequest{
    Model: "claude-sonnet-5-5",
    Messages: []map[string]any{{"role": "user", "content": "Explain this code."}},
    Extra: map[string]any{
        "thinking": map[string]any{"type": "adaptive", "display": "updates"},
        "output_config": map[string]any{"effort": "high"},
    },
})
if err != nil { panic(err) }
```

`CreateStream` and `CountTokens` also preserve thinking configuration. Parameter
pass-through does not guarantee model support; API errors are returned through
the SDK's normal error handling.

### Claude Fable 5.2

Use the exact model ID `claude-fable-5-2`. Native Messages preserves thinking and
tool content blocks. Omit `temperature`, `top_p` and `top_k`; adaptive thinking is
always enabled, and the output budget covers thinking plus the final answer.
For tools, set `Extra["tool_choice"]` to `map[string]any{"type": "auto"}`, not
`any` or a forced tool. Fable 5.1 and Fable 5 remain separate model IDs; upgrade
by changing `Model` explicitly.
Count Tokens and Responses are not published for this model. Consult the
[current model page](https://platform.acedata.cloud/models/claude-fable-5-2?m=chat)
for account availability and package-dependent prices; model discovery alone does
not guarantee a successful generation.

```go
client, err := acedatacloud.NewClient(
    acedatacloud.WithAPIToken("<token>"),
    acedatacloud.WithBaseURL("https://api.acedata.cloud"),
)
if err != nil { panic(err) }
response, err := client.Chat().Messages().Create(ctx, acedatacloud.MessagesRequest{
    Model: "claude-fable-5-2",
    Messages: []map[string]any{{"role": "user", "content": "Explain this code."}},
    MaxTokens: 4096,
    Extra: map[string]any{"output_config": map[string]any{"effort": "high"}},
})
if err != nil { panic(err) }
```

## OpenAI embeddings

`client.OpenAI().Embeddings().Create` accepts a string, `[]string`, `[]int`, or
`[][]int` as `Input`. Use `EncodingFormat` to request `float` or `base64` output.

```go
dimensions := 256
embeddings, err := client.OpenAI().Embeddings().Create(ctx, acedatacloud.OpenAIEmbeddingsRequest{
    Model:      "text-embedding-3-small",
    Input:      []string{"first passage", "second passage"},
    Dimensions: &dimensions,
})
```

## Veo video and GPT Image

The provider-specific `client.Veo()` supports text, image frames, ingredients,
and `get1080p` using `/veo/videos`. `Generate` returns a `TaskHandle` for
`/veo/tasks`. Use the same handle to retrieve an existing task or wait for it.

```go
handle, err := client.Veo().Generate(ctx, acedatacloud.VeoGenerateRequest{
    Action:     acedatacloud.VeoActionImageToVideo,
    Model:      acedatacloud.VeoModel31Lite,
    Prompt:     "A slow camera move between the two frames",
    Resolution: acedatacloud.VeoResolution1080p,
    ImageURLs:  []string{firstFrameURL, lastFrameURL},
})
if err != nil { panic(err) }
result, err := handle.Wait(ctx, 3*time.Second, 5*time.Minute)
if err != nil { panic(err) }
fmt.Println(result)
```

New Veo requests should explicitly select `VeoModel31Lite`. Generation is 8 seconds
at `VeoResolution720p` (server default when omitted) or `VeoResolution1080p`, not
4K or GIF. Existing model IDs remain accepted and generate with Veo 3.1 Lite at
the requested ID's original price; the SDK does not rewrite them.
See the [Veo guide](https://platform.acedata.cloud/documents/veo-videos?lang=en)
and [current pricing](https://platform.acedata.cloud/services/veo?tab=pricing).

For GPT Image, use `client.OpenAI().Images().Generate` and `.Edit`. Set typed
options such as `Quality`, `Size`, `InputFidelity` for edits, or `Async`.
The methods return the API response map. When it contains a `task_id`, pass that
same ID to `client.Tasks().Get(ctx, "openai", taskID)` or `client.Tasks().Wait`.
These methods use JSON, including URLs for source images. The API also documents
a separate multipart form for edits using local files.

`client.OpenAI().Tasks().Retrieve` accepts the returned `task_id` or the original
custom `trace_id`. `RetrieveBatch` accepts task or trace ID lists and supports
application, user, type, time-range, and pagination filters.

```go
task, err := client.OpenAI().Tasks().Retrieve(ctx, acedatacloud.OpenAITaskRetrieveRequest{
    ID: taskID,
})
tasks, err := client.OpenAI().Tasks().RetrieveBatch(ctx, acedatacloud.OpenAITaskBatchRequest{
    TraceIDs: []string{traceID},
})
```

## Images (task-based)

```go
handle, _, err := client.Images().Generate(ctx, acedatacloud.ImageGenerateRequest{
    Prompt:   "a cyberpunk cat",
    Provider: "nano-banana",
})
// Poll until completion (or use handle.Get(ctx) to check once)
res, err := handle.Wait(ctx, 3*time.Second, 5*time.Minute)
```

### Nano Banana 3

The native `client.NanoBanana().Generate` also accepts `Model: "nano-banana-3"`
for generation and reference-image editing at 1K, 2K, 4K, or 8K. Only
Nano Banana 3 supports `Resolution: "8K"`; it has no `:official` variant.
Use `AspectRatio` for the frame: the expanded choices are
`21:9`, `5:4`, `4:5`, `1:4`, `4:1`, `1:8`, and `8:1`; support depends on the
model, and Nano Banana 3 supports the four long ratios. For square images,
1K / 2K / 4K / 8K produce 1024 / 2048 / 4096 / 8192 pixel sides.

Nano Banana 3 costs 0.28 Credits per successful image at 1K or 2K,
0.44 Credits at 4K, and 0.71 Credits at 8K. `Count` requests 1–4 images (default 1); settlement uses
successful outputs, not the requested count. See the
[English Nano Banana guide](https://platform.acedata.cloud/documents/nano-banana-images-integration?lang=en)
and [current pricing](https://platform.acedata.cloud/services/nano-banana?tab=pricing).
For Gemini's native format instead, use `client.Gemini().GenerateContent` with
`Model: "gemini-nano-banana-3"`; see the [Gemini API reference](https://platform.acedata.cloud/documents/gemini-generate-content-api?lang=en).
Use your [General application API key](#get-your-ace-data-cloud-api-key), not an account token;
see the [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en).

The returned handle polls `/nano-banana/tasks` for the original task ID.
After `handle.Wait` completes, `handle.URLs()` exposes completed `data[].image_url` values.

Only Nano Banana 3 accepts `Background: "auto"`, `"opaque"`, or `"transparent"`;
transparent output is a PNG with an Alpha channel. For reference-image layer
splitting, call the native method with `Action: "edit"`, `Model: "nano-banana-3"`,
your `ImageURLs` and `Prompt`, `Layers` pointing to `true`, and `Count: 1`.
Omit `Background` or use `"auto"` or `"opaque"`, not `"transparent"`.
Wait on that same handle; read `response.data` in the returned task state and
composite its `image_url` values in ascending `z_index` order. Index 0 is the
opaque base with occluded areas filled in; later PNGs are transparent foregrounds
sharing the same canvas. One successful layer set is billed once at the selected
resolution, not per layer. `Layers: nil` omits the field; a pointer to `false`
preserves explicit false.

### Nano Banana 2.1

For edits on every Nano Banana model, omit `AspectRatio` to let the model use
the reference image's frame. `Resolution` independently selects the resolution
tier; exact pixel dimensions depend on the model. Explicit `AspectRatio: "auto"`
selects the closest supported preset when the prompt specifies a ratio,
orientation or layout; otherwise edits use the reference-image frame strategy
and generation uses the default frame. A prompt asking only for higher clarity
or 2K also uses the reference-image strategy. Set a specific ratio for a fixed frame.

Select `Model: "nano-banana-2.1"` explicitly for generation or editing at
1K, 2K, or 4K. Omitting `Model` still uses `nano-banana`; there is no
`nano-banana-2.1:official` variant.

```go
handle, err := client.NanoBanana().Generate(ctx, acedatacloud.NanoBananaGenerateRequest{
    Action: "generate",
    Model: "nano-banana-2.1",
    Prompt: "A blue ceramic vase on a cream background",
    Resolution: "2K",
    AspectRatio: "1:1",
})
if err != nil { panic(err) }
if _, err = handle.Wait(ctx, 3*time.Second, 5*time.Minute); err != nil { panic(err) }

editHandle, err := client.NanoBanana().Generate(ctx, acedatacloud.NanoBananaGenerateRequest{
    Action: "edit",
    Model: "nano-banana-2.1",
    Prompt: "Change the vase to green; preserve the background",
    ImageURLs: handle.URLs(),
    Resolution: "4K",
})
if err != nil { panic(err) }
if _, err = editHandle.Wait(ctx, 3*time.Second, 5*time.Minute); err != nil { panic(err) }
```

`OpenAIImageModelNanoBanana21` also works with `client.OpenAI().Images().Generate`
and `.Edit` using `OpenAIImageRequest` (`Image` for editing). Those methods use
the OpenAI-compatible fields and return response maps, not task handles.

### GPT Image 2.5 / 2.6 quality

`client.OpenAI().Images().Generate` and `.Edit` pass
`OpenAIImageRequest.Extra["quality"]` through unchanged. GPT Image models accept
`auto`, `low`, `medium`, and `high`; 2.5 and 2.6 Flare/Sunburst models
(including `:reverse` and `:official` variants) additionally accept `xhigh` and
`max`.

For both methods, `OpenAIImageModelGPTImage26FlareReverse` and
`OpenAIImageModelGPTImage26SunburstReverse` send the full
`gpt-image-2.6-flare:reverse` and `gpt-image-2.6-sunburst:reverse` model IDs.
These are explicit aliases of their unsuffixed names, as are the 2.5 aliases.
Use a complete model ID, not `gpt-image-2.6`; the SDK does not select a fallback.
The server may use GPT Image 2.5 Flare during automatic recovery for 2.0 / 2.5
reverse models, while preserving the requested model and per-successful-image
billing; 2.6 does not configure cross-model substitution.
`gpt-image-2`, both 2.5 models, and their `:reverse` aliases have a base price
of **0.19 Credits per successful image**. The 2.6 Flare/Sunburst models and their
`:reverse` aliases have a base price of **0.22 Credits per successful image**.
Official-channel requests are billed by actual token usage, not a fixed fee per
image; 2.6 uses the same official rates as 2.5. Check current account pricing and
usage records for final charges.

Both 2.6 models use the existing raster parameters in `OpenAIImageRequest.Extra`:
`output_format` is `png`, `jpeg`, or `webp` (plus GIF for GPT Image 2.6; SVG is not supported), and `size` is `auto`
or `WIDTHxHEIGHT`. Explicit dimensions must be multiples of 16, with a longest
side of at most 3840, 655,360–8,294,400 total pixels, and an aspect ratio of at
most 3:1. Use `Edit` for image URLs and `EditMultipart` for local files. Pass other form
options in the string map, the reference files in order, and an optional mask.

```go
result, err := client.OpenAI().Images().EditMultipart(
    ctx,
    map[string]string{"prompt": "Add a hat", "model": "gpt-image-2.6-flare"},
    []acedatacloud.OpenAIImageFile{{Filename: "reference.png", Data: imageBytes}},
    nil,
)
```

## Maestro video production

Use the provider client to request one finished video in one language:

```go
handle, err := client.Maestro().Generate(ctx, acedatacloud.MaestroGenerateRequest{
    Prompt: "Explain vector databases to beginners in 20 seconds",
    Langs: []string{"en"},
    Aspect: "9:16",
    Duration: 20,
    Scenario: "narrated",
})
if err != nil { panic(err) }
result, err := handle.Wait(ctx, 3*time.Second, 10*time.Minute)
if err != nil { panic(err) }
```

Omitting `Langs` defaults to `[]string{"zh-cn"}`; an explicit slice must contain
exactly one language. Create separate tasks for other languages. The completed
result contains one video in `response.data.variants`. To revise a video, use
`Action: "remix"`, `"edit"`, or `"extend"` with `RefTaskID: handle.ID`.

There is no quality tier: all videos use 1080p/30fps and target durations of
5–300 seconds. Successful tasks cost **0.7 Credits per actual delivered second**,
with integer billed seconds capped at the requested duration (falling back to
that duration if it cannot be read). All scenarios, actions, and languages have
the same rate; failed tasks and `/maestro/tasks` polling are free.

`Style` accepts a freeform visual hint as well as named presets. `Voice` accepts
named voice presets or a 32-character hexadecimal voice `reference_id`; pass it unchanged.

## Suno section replacement and charges

For new songs and Studio projects, choose `chirp-v6.1`, `chirp-v6.1-wild`, `chirp-v6`, `chirp-v6-wild` or
`chirp-v6-mini`. If omitted for song generation, the server defaults to
`chirp-v6`; the SDK leaves the field unset. Existing model IDs remain accepted
at their original rates. Check [current Suno pricing](https://platform.acedata.cloud/services/suno?tab=pricing)
and the [song guide](https://platform.acedata.cloud/documents/suno-audios-integration?lang=en).

For `Action: "remaster"`, leave `Model` unset and pass the source `AudioID`.
`VariationCategory` accepts `subtle`, `normal` (server default), or `high`.
Remaster results may omit `model`; read the actual result rather than assuming
V6 was used. Keep the original task ID for queries after a timeout.

Use the completed song's `data[].id`, not the task ID. Listen to the source and
use `client.Suno().Timing` to choose a complete phrase; replace the example ID
and 30–50 second interval with your own. Supply only local new lyrics, preferably
the same text in `Lyric` and `Prompt`, not the whole song.

```go
localLyrics := "Evening winds along the quiet lane\nCarry our story home again"
task, err := client.Suno().Generate(ctx, acedatacloud.SunoGenerateRequest{
    Action: "replace_section",
    AudioID: "YOUR_COMPLETED_AUDIO_ID",
    Model: "chirp-v6",
    Lyric: localLyrics,
    Prompt: localLyrics,
    ReplaceSectionStart: 30.0,
    ReplaceSectionEnd: 50.0,
    ReplaceSectionResultMode: "full_song",
})
if err != nil { panic(err) }
result, err := task.Wait(ctx, 3*time.Second, 10*time.Minute)
if err != nil { panic(err) }
songs := result["response"].(map[string]any)["data"]
_ = songs
```

Omitting `ReplaceSectionResultMode` uses the server's `full_song` default:
two complete songs, with no further `concat`. Listen to both results and check
`audio_url`, `duration`, new words and transitions. Success does not guarantee
word-for-word lyrics or the original duration; the `Duration` request field
cannot lock a replacement's length. Returned `lyric` is metadata, not a
transcription, and may be empty if source lyric timing is unavailable.

For another edit, use the selected complete song's `id` and recheck its timing;
do not reuse old coordinates or send its whole returned lyric as local input.
For manual selection, set `ReplaceSectionResultMode: "candidates"`, then call
`client.Suno().Generate` with `Action: "concat", AudioID: selectedCandidateID`
and wait for the complete song. Candidates are unstitched clips, possibly with
context. If results still sing old words or grow too long, check the source,
interval and local lyrics, then the other result; more polling cannot change
completed audio. Keep the task ID, source ID, request and result audio for support.

Standard successful-request charges are **0.56 Credits** for `Action: "stems"`
(vocals and accompaniment together count once), **0.08 Credits** for
`client.Suno().Lyrics` (multiple candidates still count once), and **0.15 Credits**
for `client.Suno().Voices`. Failed requests are not charged; applicable discounts
follow the actual bill. `all_stems`, `extract_stem` and other actions have their own
prices, not the `stems` rate.

## Producer action-specific inputs

Use `client.Producer().Generate` with `ProducerGenerateRequest{Action: "generate",
Prompt: "A jazz song"}` for inspiration mode (`Custom: false` by default). For custom
vocals, set `Custom: true` and provide `Lyric`; for custom instrumental music, set
`Custom: true, Instrumental: true` without inventing lyrics or a prompt.
Extensions require `AudioID`, positive `ContinueAt` (seconds, including fractions),
and `Lyric` unless instrumental. Covers, variations, section replacement,
vocal/instrument swaps, and stems require the source `AudioID`. Omitted `Lyric`
and `Prompt` fields are no longer sent for every action; generation still returns
a task handle.

## Kling reference-video billing

Use `client.Kling().Generate` with `KlingGenerateRequest.VideoList` containing
`map[string]any{"video_url": referenceURL, "refer_type": "feature"}` and
`Model: "kling-o1"` or `"kling-v3-omni"`.
Reference videos use a separate billing tier: **1.202 Credits/second** in `std`
mode and **1.602 Credits/second** in `pro` mode. For a 5-second O1 result,
`std` / `pro` cost **4.005 / 5.340 Credits** without a reference video, or
**6.010 / 8.010 Credits** with one.

`refer_type: "base"` (the default) edits may follow the reference video's length;
billing uses the actual output duration rounded to the nearest integer second.
`refer_type: "feature"` uses the requested `Duration`. After `handle.Wait`, read
`usage.reference_video_seconds` in the completed task's `response` map for the final billed seconds;
the request-time estimate can differ from the final charge. This is response
usage, not a request parameter. Image references and first/last frames alone do
not trigger reference-video billing. Do not combine `VideoList` with
`GenerateAudio: true`.

## Suno music processing

`client.Suno().Persona(ctx, acedatacloud.SunoPersonaRequest{Name: name, AudioID: audioID})`
creates a singer style with `POST /suno/persona`; creation still follows the
endpoint's pricing rules. Listing with `GET /suno/persona` and deleting with
`DELETE /suno/persona` are free and require no extra billing-bypass header.
Normal API authentication still applies. The SDK currently provides only the
creation helper; listing and deletion require direct HTTP requests, not calls
to `.Persona(...)`.

For a private voice created by `client.Suno().Voices`, upload the original
song with `client.Suno().Upload(ctx, acedatacloud.SunoUploadRequest{
AudioURL: sourceURL, PersonaID: personaID})`. This field is supported only for
standard uploads (the default), not `Extra: map[string]any{"mode": "enhanced"}`.
After upload succeeds, use its `data.audio_id` as `SunoGenerateRequest.AudioID`,
with `Action: "upload_cover"` and the same `PersonaID`. Do not reuse a song ID
uploaded without that voice association. Voice creation, upload, and cover
must use the same service channel. `VocalGender` is not required and cannot
replace `PersonaID`.

Before a cover or extension, optionally call
`client.Suno().Availability(ctx, acedatacloud.SunoAvailabilityRequest{AudioID: audioID})`.
Use the song's `audio_id` from a completed task, not its `task_id`. This is a
synchronous API-token-authenticated check, currently without a Credits charge;
it returns the response map and an error, not a task handle to poll.
To check a persona instead, use `SunoAvailabilityRequest{PersonaID: personaID}`
with the original application and caller identity on a route supporting persona
checks. Send exactly one ID. `result["data"].(map[string]any)["available"]` may be
`false` for a verified private cloned voice whose associated account is offline;
check again later. `true` is positive evidence, not a guarantee of later generation
success. An inconclusive check returns an error, including
`503 availability_unknown`; never convert an error into `false`. Preserve the
error code and trace ID.

Suno requests are automatically retried, within `WithMaxRetries`, only when the
response contains the literal boolean `error.retryable: true`. False, omission,
a network failure or a timeout does not permit automatic resubmission. Recover
an uncertain submission by querying its original `task_id`, not creating a new
song. See the [Suno guide](https://platform.acedata.cloud/documents/suno-audios?lang=en).

Use `client.Suno().Generate` with `SunoGenerateRequest{Custom: true, Lyric: lyric,
Style: style, NegativeTags: negativeTags}` for custom-mode music. `NegativeTags`
describes styles or genres to exclude; there is currently no fixed character
limit, but overly long input may still fail, so keep it concise. The SDK sends
it as `negative_tags` without truncation.

A downloadable audio file does not guarantee that its `audio_id` remains usable
for covers, extensions or stem separation. If processing returns
`suno_processing_unavailable`, keep the original `task_id` (the task handle's
`ID`, when available) and the error's `TraceID()` for support. The related codes
`suno_model_unavailable` and `suno_processing_failed` mean the selected model is
unavailable for that operation or processing returned no audio, respectively.
Suno can also return `api_error` with the message
`the account may have been offline`; this is a server error, not an SDK
authentication error.
These HTTP 500 errors retain their `Code()`, `TraceID()` and `Body()` through
the `Error` interface. Retrieve an existing task rather than submitting a
replacement generation just to check its result.

## Fish voice models

`client.Audio().ListFishModels` looks up models by title, tag, language, or
author. `GetFishModel` retrieves the model with the supplied ID.

```go
pageSize := 10
models, err := client.Audio().ListFishModels(ctx, acedatacloud.FishModelListOptions{
    PageSize: &pageSize,
    Language: "en",
})
model, err := client.Audio().GetFishModel(ctx, modelID)
```

`client.Fish().Model(ctx, acedatacloud.FishModelRequest{Title: title, Voices: audioURL})`
creates a reusable voice from a single publicly downloadable audio URL string,
not an array or a multipart upload. Prefer a direct URL ending in `.mp3` or
`.wav`. Successful creation returns the model map directly (HTTP 201); its `_id`
can be used as `ReferenceID` in `client.Fish().Generate`.

Created voices are stored publicly long-term and may be searched and used by
other users. Omit `Visibility`: passing `private` or `unlist` does not make the
voice private. For temporary reference audio without creating a saved model,
use `FishGenerateRequest.References` instead of creating a model.

## More resources

```go
// Video / audio task-based generation (sora|luma|veo|kling|hailuo|seedance|wan|pixverse, suno|producer|fish)
vh, _, _ := client.Video().Generate(ctx, acedatacloud.VideoGenerateRequest{Prompt: "a cat", Provider: "kling"})
ah, _, _ := client.Audio().Generate(ctx, acedatacloud.AudioGenerateRequest{Prompt: "lofi beat", Provider: "suno"})

// Web search, face transforms, short URLs
client.Search().Google(ctx, acedatacloud.SearchRequest{Query: "AceDataCloud"})
client.Face().Swap(ctx, "https://a.png", "https://b.png", nil)
client.ShortURL().Create(ctx, "https://acedata.cloud", "", nil)
```

## Paying per request with x402

```go
import (
    acedatacloud "github.com/AceDataCloud/SDK/go"
    x402 "github.com/AceDataCloud/X402Client/go"
)

signer, _ := x402.NewEVMSignerFromPrivateKey("0x<your-key>")
handler := x402.NewHandler(x402.HandlerOptions{
    Network:   "base",
    EVMSigner: signer,
})

client, _ := acedatacloud.NewClient(acedatacloud.WithPaymentHandler(handler))
// Any call to a paid endpoint will be settled on-chain automatically.
```

## Errors

All API-level errors implement the `Error` interface and are typed:

| Error                      | Condition |
|----------------------------|-----------|
| `*AuthenticationError`     | 401 / missing token / expired token |
| `*RateLimitError`          | 429 |
| `*ValidationError`         | 400 / bad request |
| `*InsufficientBalanceError`| code=`used_up` |
| `*ResourceDisabledError`   | code=`disabled` |
| `*ModerationError`         | 403 |
| `*TimeoutError`            | network/task timeout |
| `*APIError`                | generic catch-all |

Use `errors.As` to type-assert:

```go
var rl *acedatacloud.RateLimitError
if errors.As(err, &rl) { /* backoff */ }
```

## Testing

```bash
cd go
go vet ./...
go test ./...
```

### GPT Image 2.6 native GIF

GIF generation and editing are available for `gpt-image-2.6-flare`, its `:reverse`/`:official` variants, and all `gpt-image-2.6-sunburst` variants.  Use `output_format="gif"` in Python, `outputFormat: "gif"` in TypeScript, or `OutputFormat: "gif"` in Go. Frame controls are `frame_count`/`frame_duration_ms` (Python), `frameCount`/`frameDurationMs` (TypeScript), and `FrameCount`/`FrameDurationMS` (Go).

GIF defaults to a 512x512 preview, 9 frames and 200 ms per frame; actual dimensions may be adjusted by the model. The static 4K presets (`3840x2160`, `2160x3840`) remain supported for PNG/JPEG/WebP generation and editing on all 2.6 variants. GIF has separate size/frame constraints.

GPT Image 2.6 supports `complexity="low"|"medium"|"high"` (omitted: model default high). Static edits accept `markup`: a PNG with transparent pixels, matching the first reference after orientation, up to 16,777,216 pixels per image and 40MB for the annotation. JSON accepts an HTTPS URL, PNG data URL or an object containing only `image_url`; multipart accepts an annotation file. Do not combine markup with mask, GIF or prompt_rewriter. GIF frame count is 2–16; frame duration is 20–655350ms, rounded to 10ms. GIF rejects masks, custom compression and partial streaming. Pricing is unchanged.


## ACE Music

For enabled MIDI, image and video references, use `Acemusic().UploadAsset`, `GetAsset` and `ListAssets`. Import a public HTTPS URL with its type, save the original task ID and use the completed task’s `response.data.id` and `response.data.type` as `AssetID` and `AssetType` for a v1.1 idea generation. Import and generation are separately priced. Asset details and paginated history are free and synchronous.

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
