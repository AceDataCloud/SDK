# Nano Banana by Ace Data Cloud for Make

Use Nano Banana in Make with your **Ace Data Cloud application API token**. This standalone app project provides **Generate a Nano Banana image**, **Get a Nano Banana task**, and **Make an API call**. Independent integration provided by Ace Data Cloud; no third-party official status or affiliation is claimed.

[简体中文](README.zh-CN.md) · [Current pricing](https://platform.acedata.cloud/models?utm_source=make&utm_medium=integration&utm_campaign=evergreen)

**Community directory name:** `Nano Banana` under the current form's service-only naming rule; **provided by Ace Data Cloud** is the integration identity in the description/publisher page. This README title is not an approved directory label. [Submission rules checked 2026-10-19](../COMMUNITY_SUBMISSION.md).

## 1. Install the correct integration

**Official Make installation URL: pending.** This is an independently deployable source project, not a published Make app. After publication, use the real approved install link and verify the integration provider is **Ace Data Cloud**. A similarly named app by someone else is not this integration.

For an authorized private test, follow the [pairing guide](../README.md#set-up-a-private-testing-app) with this directory's `makecomapp.json`. Inspect existing apps first; reuse the intended existing Nano Banana private app. Use a distinct app ID/origin from Suno, chat and the other service projects. Zone, remote app/version, organization/team and development credential remain unassigned; do not paste example values as real deployment facts.

![Official Make private-module picker reference](../suno/_assets/tutorial/make-official-module-picker.png)

Official Make Geocodify screenshot, downloaded 2026-10-17; original capture date/version unknown. It illustrates the real module picker and does not show Nano Banana installed. [Screenshot provenance](../suno/ASSET_SOURCES.md).

## 2. Register, sign in and obtain a service-enabled API token

1. Open [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications?utm_source=make&utm_medium=integration&utm_campaign=evergreen), sign in and open **General Application**.
2. On **General Application**, Use your saved application key or choose **Manage Keys → Create**. Protected keys are shown only once. Save the raw value privately when issued. A masked preview cannot authenticate requests. Check service access, balance and [current pricing](https://platform.acedata.cloud/services/nano-banana?tab=pricing). A `platform-...` account token cannot replace this generation key.

![Copy the General application API key](../suno/_assets/tutorial/get-api-key-en.png)

This is an existing, credential-redacted Ace platform screenshot recovered 2026-10-18 from the pinned SunoDify guide; it is not Make installation evidence. Use your own name.

3. In the installed Make app, click **Create a connection** and paste the raw value into **Ace Data Cloud API token**. Do not add `Bearer `, use a `platform-...` management token, or confuse it with the Make deployment key.
4. Save. Only the model-list GET runs for validation; this does not prove paid service access. Keep tokens out of prompts, blueprints, screenshots and universal-module custom headers.

## 3. Generate once and retrieve the same task

One generated image only: `action=generate`, `count=1`, Nano Banana 2 / 2.1 / 3 / Pro, aspect ratio and 1K/2K/4K resolution; 8K is available only with Nano Banana 3. The Lite model is excluded from this module because it supports only 1K. Image editing/reference inputs, transparent backgrounds and layer splitting are not exposed by this generation module. Its result uses image_url, not the GPT Image url field.

After checking the selected model's current restrictions/prices and obtaining an execution budget:

1. Add **Generate a Nano Banana image** and configure the native fields below. Model, size/resolution, duration and quality are explicit choices, not silent substitutions. Example prompt: `A small paper fox on a blue desk, clean illustration, no text.`. Verify model-specific constraints before running.

| Make field | Offered values / meaning |
| --- | --- |
| Image description | Describe one image. Reference-image editing is not exposed. |
| Nano Banana model | Nano Banana 2, Nano Banana 2.1, Nano Banana 3, Nano Banana Pro |
| Aspect ratio | 1:1, 16:9, 9:16, 4:3, 3:4, 21:9, 5:4, 4:5, 1:4, 4:1, 1:8, 8:1 (model-dependent) |
| Resolution | 1K, 2K, 4K; 8K only with Nano Banana 3 |

2. Run creation **once**. It sends `/nano-banana/images` with `async=true`, no callback placeholder, no automatic model fallback or application-error retry, and returns `task_id`, `status=pending`, `success=false`. An accepted task is not finished media.
3. Add **Get a Nano Banana task**. Map the creation module's **Task ID** with Make's variable picker; it posts `{"action":"retrieve","id":"<same-task-id>"}` to `/nano-banana/tasks`. Query that ID in a lookup-only scenario if pending; do not replay the generation route.
4. Use **Completed image URL** only when **Status=succeeded** and **Terminal success=true**. The module requires: finished_at exists, response.success=true, exactly one data item has image_url. Pending/failed/unknown/string response envelopes and unsupported cardinality do not produce final media. Only safe task/trace/status fields and the media URL are mapped; internal request/user/credential data is not returned.
5. Check the one generation's usage record and current account package conversion; Make operation credits and Ace API Credits are separate. Scenario/transport replay may duplicate a billed request, so inspect [request history](https://platform.acedata.cloud/console/usages?utm_source=make&utm_medium=integration&utm_campaign=evergreen) before any resubmission.

## Optional project keys and model choices

For a separately revocable `Make Nano Banana` key, use **Manage Keys → Create**
and the [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en).
Review expiration, usage limit and allowed APIs: generation needs
`/nano-banana/images`, lookup needs `/nano-banana/tasks`, and the connection uses
free `GET /v1/models`. Task lookup permission does not grant generation permission.

Nano Banana 3 supports 1K, 2K, 4K and 8K: 1K / 2K cost 0.28 Credits per successful
image, 4K costs 0.44 Credits, and 8K costs 0.71 Credits. Ratios depend on the selected model; Nano Banana 3
supports the long `1:4`, `4:1`, `1:8` and `8:1` frames. Consult the
[English Nano Banana guide](https://platform.acedata.cloud/documents/nano-banana-images?lang=en)
and [current pricing](https://platform.acedata.cloud/services/nano-banana?tab=pricing).
No model or frame fallback is performed.

## 4. Free verification and troubleshooting

Start with **Make an API call → GET /v1/models**. With a task already owned by your account, run **Get a Nano Banana task** in a separate lookup-only scenario. No new generation is required for this check. HTTP POST task retrieval is a read operation; the generate module is billable.

| Symptom | Action |
| --- | --- |
| No official install link | Publication is pending; do not treat GitHub source as an installed/public app. |
| 401 / restricted credential | Check raw token, expiration, allowed APIs, service access, balance and usage limit. |
| 400 / unsupported choice | Check this service's exact model, case-sensitive resolution and allowed size/duration; do not copy another service's fields. |
| Pending / empty media | Query the same ID; a preview or green scenario is not terminal media success. |
| Failed / string or unexpected response | Inspect original task/trace; the app does not guess a success result or auto-generate again. |
| 429 / timeout / 5xx | Inspect request history before resubmitting. No automatic paid application-error retry is configured. |

## Development and publication

From the SDK repository root:

```bash
python3 scripts/validate_make_app.py --schema-root /path/to/vscode-apps-sdk --app-root examples/make/nano-banana
python3 -m unittest discover -s scripts/tests -v
```

All service projects use standard test discovery and official Make schemas. Limited offline IML-expression simulations are not Make's actual engine. No custom-IML enablement or extra permissions are required by the source. See [PUBLICATION.md](PUBLICATION.md) for brand, review, scenario, install and legal gates. No real account installation, official listing, generation/billing proof or conversion is claimed.
