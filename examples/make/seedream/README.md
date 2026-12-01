# Seedream by Ace Data Cloud for Make

[中文](README.zh-CN.md)

This standalone Make Apps Editor app generates a single 2K image from a description or edits one HTTPS reference image. It offers Seedream 5.0 Pro, 5.0 Lite, 4.5, and 4.0.

1. Follow the [private Make app setup](../README.md#set-up-a-private-testing-app) for a dedicated Seedream app. Add its actual zone, app ID, and version to this directory's `makecomapp.json` before deploying the components.
2. Connect a raw [Ace Data Cloud application API key](https://platform.acedata.cloud/console/applications?utm_source=make&utm_medium=integration&utm_campaign=evergreen) with access to `/v1/models`, `/seedream/images`, and `/seedream/tasks`. Enter the token without `Bearer`. Use the universal module to run the free `GET /v1/models` request.
3. Use **Generate a Seedream image** with a description and model, or **Edit a Seedream image** with the same fields and one HTTPS reference image. Both actions submit an asynchronous request to `POST /seedream/images`.
4. Map the returned `task_id` into **Get a Seedream task**. While pending, check the same ID again after a delay. Use **Completed image URL** once the task succeeds. Check task and usage history before resubmitting after an ambiguous error.

Generation and edits use [current Ace Data Cloud pricing](https://platform.acedata.cloud/models?utm_source=make&utm_medium=integration&utm_campaign=evergreen). Task lookup is free through the Ace Data Cloud API. Make operations have separate costs. Make installation and directory listing are pending.

[Seedream API reference](https://docs.acedata.cloud/openapi/seedream.json) · [Publication packet](PUBLICATION.md)
