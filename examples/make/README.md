# AceDataCloud for Make

[ACE Music for Make](acemusic/README.md) provides a standalone source app for song generation, reference audio, lyrics and original-task recovery.

This directory is a source-controlled [Make Apps Editor local app](https://developers.make.com/custom-apps-documentation/get-started/make-apps-editor/apps-sdk/local-development-for-apps), with a Basic Connection, **Create a chat completion** action, and **Make an API call** universal module. The app calls only `https://api.acedata.cloud`.

**Current state:** The local components have not been installed in a Make account or run in a Make scenario. `makecomapp.json` has no origin until a Make developer pairs it with a private custom app. This is an Apps Editor project, not a Make scenario blueprint or a public listing.

Looking for music rather than chat? The independently deployable [Suno by Ace Data Cloud app project](suno/README.md) provides **Generate Suno music**, **Get a Suno task**, and a universal module. It is prepared for a service-specific installation and directory review; its public Make install link is still pending. The Suno project is the first service-specific app, while this parent project remains the chat companion.

| Independent service app | Main action | Same-ID query | Publication |
| --- | --- | --- | --- |
| [Suno](suno/README.md) | Description-based music | Get a Suno task | Pending |
| [Seedance](seedance/README.md) | Text-to-video with content array, duration and audio | Get a Seedance task | Pending |
| [HappyHorse](happyhorse/README.md) | Text-to-video with t2v models and uppercase resolution | Get a HappyHorse task | Pending |
| [GPT Image](gpt-image/README.md) | One URL-format image with explicit model, size and quality | Get a GPT Image task | Pending |
| [Nano Banana](nano-banana/README.md) | One generated image with aspect ratio and resolution | Get a Nano Banana task | Pending |
| [ACE Music](acemusic/README.md) | Generate songs from an idea or custom lyrics | Retrieve task (ACE Music) | [Pending](acemusic/PUBLICATION.md) |
| [Veo](veo/README.md) | Generate a video from text or frame images | Get a Veo task | [Pending](veo/PUBLICATION.md) |
| [Google SERP](serp/README.md) | Get one page of Google search results | — | [Pending](serp/PUBLICATION.md) |
| [Seedream](seedream/README.md) | Generate or edit one 2K image | Get a Seedream task | [Pending](seedream/PUBLICATION.md) |
| [Wan](wan/README.md) | Generate a video from text or a first frame | Get a Wan task | [Pending](wan/PUBLICATION.md) |

Each child directory has its own manifest, complete deployment files, service-specific inputs, EN/ZH onboarding, and publication packet. These are independently deployable source projects, not publicly installed Make apps. Configure separate cloud app identities and never deploy one service's manifest into another service's origin.

## Get your AceDataCloud API token

1. Open [AceDataCloud → Applications](https://platform.acedata.cloud/console/applications?utm_source=make&utm_medium=integration&utm_campaign=evergreen). Sign in or register, then open **General application** (initialize it if needed), or a dedicated application with access to the chat model you intend to use.
2. Choose **Keys / Manage Keys → Create** and name a separate key for Make. Review its expiration, usage limitation, allowed APIs, and application balance before copying it. A task-query permission does not grant generation permission. Any trial allowance is whatever your account currently displays.
3. Copy only the raw token into the Make Connection password field. An application API key is different from a `platform-...` account-management token and from the Make deployment API key used below.

![Copy an application API key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

![Create a separately named key with optional restrictions](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/create-api-key-en.png)

These links carry Make source tags. They provide an acquisition entry point; a successful click alone does not prove registration, installation, or first-use attribution.

## Set up a private testing app

1. In the intended Make organization and zone, inspect **My apps** in the Make Apps Editor first. Reuse an existing AceDataCloud private testing app if one has already been created; record its actual app ID and version. Create a **private Custom App** only after confirming there is no intended existing app, using an available ID such as `acedatacloud` and label **AceDataCloud**. Keep it private during testing.
2. Create a Make API key with `sdk-apps:read` and `sdk-apps:write` scopes. Save it only to `examples/make/.secrets/apikey`; that directory is git-ignored. Install and configure the [Make Apps Editor for VS Code](https://developers.make.com/custom-apps-documentation/get-started/make-apps-editor/apps-sdk/configuration-of-vs-code) for the same zone. This key is for deploying the app, not for connecting to AceDataCloud.
3. Add an origin to `makecomapp.json` using the actual Make zone and app ID. The app must already exist in Make. For example, after replacing the values with your own:

   ```json
   "origins": [{
     "label": "Testing",
     "baseUrl": "https://us1.make.com/api",
     "appId": "acedatacloud",
     "appVersion": 1,
     "apikeyFile": ".secrets/apikey"
   }]
   ```

   `us1`, `acedatacloud`, and version `1` above are examples, not a provisioned deployment. Use the app's zone even if it differs from the account's zone. The origin URL ends in `/api`; the Apps Editor adds `/v2/sdk/apps/...`, so do not append `/v2` yourself. `apikeyFile` is relative to the directory containing `makecomapp.json`. Preserve any existing origins belonging to other developers. See Make's [origin setup](https://developers.make.com/custom-apps-documentation/get-started/make-apps-editor/apps-sdk/local-development-for-apps/create-a-new-app-origin) and [environment configuration](https://developers.make.com/custom-apps-documentation/get-started/make-apps-editor/apps-sdk/configuration-of-vs-code).

4. Open this directory in VS Code. Right-click `makecomapp.json` and choose **Deploy to Make (beta)**. Select the testing origin and confirm creation of the Connection and both modules. Review their labels, code, output interfaces, and Base in Make's editor. [Make documents this deployment flow](https://developers.make.com/custom-apps-documentation/get-started/make-apps-editor/apps-sdk/local-development-for-apps/deploy-changes-from-local-app-to-make-app); the local development feature is beta, so use the editor's validation and inspect the installed version.
5. Create an AceDataCloud connection inside Make. Enter only the raw AceDataCloud API token in the password field, without a `Bearer ` prefix. The connection sends a free `GET /v1/models` request to validate the token. This check establishes token validity; it does not prove that a specific chat model is enabled or funded.

If a script or agent will create, run, and inspect the test scenario through the Make API, its Make token also needs `connections:read`, `connections:write`, `scenarios:read`, `scenarios:write`, and `scenarios:run`. The `sdk-apps` scopes alone cover only app development. The user or agent also needs access to the target Make team and its team ID.

Before deployment, fill the non-secret [pairing worksheet](review-readiness.md#pairing-worksheet). An empty `origins` array means there is no configured Make deployment, even if the JSON files validate locally. Keep credentials in the ignored file or Make's credential store; do not put them in the worksheet.

The Connection token is stored by Make and omitted from this repository. Both Base and Connection sanitize the Authorization header in Make request logs. Do not put either token in scenario fields, shared blueprints, screenshots, or support tickets.

## Verify in Make

Use a token authorized for chat with a small available balance and a model ID available to that account. In a private scenario:

1. Run **Make an API call** with `GET` and `/v1/models`. Confirm the module returns HTTP 200 and a `body.data` list. This request is not billable.
2. Run **Create a chat completion** once with a short prompt and a current chat model ID. Confirm the output has a completion ID, reply, model, and token usage. The action makes exactly one non-streaming `POST /v1/chat/completions` request per execution. Make's IML arrays start at 1, so the first choice is mapped as `body.choices[1]`.
3. In AceDataCloud's usage history, match that completion's time/model and confirm one charge for the one run. The returned `total_tokens` is a token count, **not** a monetary cost. The cost depends on the current model prices and account package rate.
4. For a non-billable error check, use an invalid token when creating a separate Make connection and confirm it is rejected. Optionally call an invalid GET path with the universal module and confirm the error is visible. Inspect Make's execution log to ensure Authorization is redacted.

Do not submit a public review until the installed app, connection, scenario output, charge, and redacted logs have been inspected. Record the Make app ID/zone, scenario URL and execution ID, sanitized output, and usage-history reference in the PR or an internal run record.

## Error, retry, and billing behavior

- `401` is a connection/token error; update the Make Connection. `429` retains Make's rate-limit delay and retry behavior.
- Other API errors, including `5xx`, use `RuntimeError` so Make does not apply its `ConnectionError` retry/backoff to an ambiguous **billable** chat request. A transport failure or a scenario-level replay can still repeat a call. Check the Make execution and AceDataCloud usage history before manually rerunning or resuming a scenario.
- The universal module accepts a path starting with exactly one `/` under `https://api.acedata.cloud`. Its `GET /v1/models` example is free; other paths and write methods may incur charges. Full URLs and paths starting with `//` are invalid. Do not add credentials in its custom Headers field.
- Model IDs and prices change. Keep the model input mappable and consult the current [AceDataCloud chat model catalog with pricing](https://platform.acedata.cloud/api/v1/models/?type=chat&with_pricing=true) and usage history. `/v1/models` can include models unsuitable for text chat, so it is not used as an unfiltered dropdown.

## Maintain and publish

Update these source files, deploy to a private testing app, and rerun the connection, safe GET, and one chat scenario before deploying to any shared/public version. Keep the local project and Make origin in sync with **Pull All Components from Make** when changes are made in Make's web editor. Never commit `.secrets` or connection data.

Make's [public app review prerequisites](https://developers.make.com/custom-apps-documentation/app-review/prerequisites) require a universal module, correct interfaces, secret sanitization, error handling, and fresh test scenario logs. After those checks, a public app can be [submitted for Make review](https://developers.make.com/custom-apps-documentation/app-review/request-app-review). The documented submission flow requires clicking **Publish** first; Make says the app cannot then be unpublished. Review also requires trademark and external-service terms confirmations, which the authorized owner must complete.

A [Community App](https://developers.make.com/custom-apps-documentation/community-apps/how-does-it-work) follows a separate business-review process. The documented program requires a signed Make partner, a public invite-only app, an invite link, and a developer-hosted landing page. It does not replace technical approval or establish partner eligibility. The FAQ describes policy as of July 2023, so verify current eligibility before relying on it.

Use the [release readiness checklist](review-readiness.md) to prepare both paths. Verify discoverability with the actual listing and a separate organization's successful install.

## Validate the source project

CI validates all referenced JSON files and the local manifest against the official [Make Apps Editor schemas pinned at `6ff5f3d`](https://github.com/integromat/vscode-apps-sdk/tree/6ff5f3dd9960ccbeb24de3beb1cca935de89eaa0/syntaxes). It also checks missing files and unknown connection references. To run the same check locally, install `jsonschema==4.25.1` in a development environment, check out that official revision, and run:

```bash
# Run from the SDK repository root, not examples/make.
python3 scripts/validate_make_app.py --schema-root /path/to/vscode-apps-sdk
```

Schema validation does not execute IML, validate model access, deploy an origin, or prove scenario output and billing. Those checks must run in Make as described above.
