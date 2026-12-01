# Veo by Ace Data Cloud for Make

[中文](README.zh-CN.md)

This standalone Make Apps Editor app generates a Veo video from text or from one or two ordered frame images. The generation actions submit asynchronously, and **Get a Veo task** reads the original task and returns the completed video URL and video ID.

## Set up the connection

1. Follow the [private Make app setup](../README.md#set-up-a-private-testing-app) with a dedicated Veo app in the intended Make zone. Open this directory's `makecomapp.json` in Make Apps Editor, set its origin to the actual Veo app ID and version, and deploy its components.
2. Get a raw [Ace Data Cloud application API key](https://platform.acedata.cloud/console/applications?utm_source=make&utm_medium=integration&utm_campaign=evergreen) that permits `/v1/models`, `/veo/videos`, and `/veo/tasks`. Paste the key into the Make connection's password field without `Bearer`. [API key setup](../README.md#get-your-acedatacloud-api-token)
3. Use **Make an API call** with `GET /v1/models` to check the connection for free. Before generating, check the selected Veo model's access and [current price](https://platform.acedata.cloud/models?utm_source=make&utm_medium=integration&utm_campaign=evergreen).

## Run a scenario

1. Add **Generate a Veo video from text** and enter a prompt, model, and aspect ratio. For **Generate a Veo video from images**, add the HTTPS first-frame image URL, followed by the last-frame URL when needed. The native actions use the service's default resolution.
2. Save `task_id` from the generation output. Map it to **Get a Veo task**. If the task is pending, check the same ID again after a delay.
3. When the task succeeds, map **Completed video URL** into the next module. If the task fails or the generation request times out, inspect the task or request history before resubmitting. Generation is billed separately from Make operations and task lookup.

| Module | Request |
| --- | --- |
| Generate a Veo video from text | `POST /veo/videos`, `action=text2video`, `async=true` |
| Generate a Veo video from images | `POST /veo/videos`, `action=image2video`, `async=true` |
| Get a Veo task | `POST /veo/tasks`, `action=retrieve`, original task ID |
| Make an API call | A relative API path using the saved application key |

This app's Make install link and listing are pending. [Veo API reference](https://docs.acedata.cloud/openapi/veo.json) · [Publication packet](PUBLICATION.md)
