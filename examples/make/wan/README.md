# Wan by Ace Data Cloud for Make

[中文](README.zh-CN.md)

This standalone Make Apps Editor app generates a Wan 2.6 video from text or a first-frame image. Both native actions submit an asynchronous generation and return an ID for later retrieval.

1. Follow the [private Make app setup](../README.md#set-up-a-private-testing-app) for a dedicated Wan app. Add its actual zone, app ID, and version to this directory's `makecomapp.json` before deploying the components.
2. Connect a raw [Ace Data Cloud application API key](https://platform.acedata.cloud/console/applications?utm_source=make&utm_medium=integration&utm_campaign=evergreen) with access to `/v1/models`, `/wan/videos`, and `/wan/tasks`. Enter the token without `Bearer`. Use the universal module to run the free `GET /v1/models` request.
3. Use **Generate a Wan video from text** with a description and duration. It sends `wan2.6-t2v`. Use **Generate a Wan video from an image** with an HTTPS first frame and select `wan2.6-i2v` or `wan2.6-i2v-flash`. Both modules make one async request to `POST /wan/videos`.
4. Map `task_id` to **Get a Wan task**. While pending, check the same ID again after a delay. Once the returned video is completed, map **Completed video URL** to the next module. Check task and usage history before resubmitting after an ambiguous error.

Video generation uses [current Ace Data Cloud pricing](https://platform.acedata.cloud/services/wan?tab=pricing&utm_source=make&utm_medium=integration&utm_campaign=evergreen). Make operation costs are separate. Make installation and directory listing are pending.

The native modules above remain on Wan 2.6. To use Wan 2.7 or `wan2.6-r2v-flash`, use **Make an API call** to submit to `POST /wan/videos` and query `POST /wan/tasks` with the same ID. On success, read `response.data.video_url` from the task record for these models.

[Wan video guide](https://platform.acedata.cloud/documents/wan-videos?lang=en) · [Detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en) · [Publication packet](PUBLICATION.md)
