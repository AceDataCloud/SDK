# ACE Music for Make

Open `makecomapp.json` with the Make Apps SDK extension. Bind your own Make test-app origin to this local manifest and synchronize the code files in the app editor. The checked-in source has no production origin, application IDs, or credentials.

Sign in to [Applications](https://platform.acedata.cloud/console/applications) and open **General Application**. Use your saved application key or choose **Manage Keys → Create**. Protected keys are shown only once. Save the raw value privately when issued. A masked preview cannot authenticate requests.

![Copy the General Application API key using the button marked 1](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

Paste the raw key into **AceDataCloud API token** in the Make connection. The key needs ACE Music access. The connection check reads one page of your task history.

To make a song, choose `acemusic-v1.1`, enter a prompt, and submit once. Save the returned `task_id` and map it to **Retrieve task (ACE Music)**. While the task is pending, check the same ID again; when it succeeds, use `audio_urls` to listen or download. A full song group delivers two candidates. Completed tracks in a partially failed group remain available.

Disable automatic resubmission of song and asset writes. They no longer support `Idempotency-Key`. If the receipt or lookup shows `submission_unknown`, stop polling and save the task ID, trace ID, and error for support. This status does not mean the task succeeded or failed. If the response was lost, check task history rather than replaying the submission.

For a mashup, enter two or three distinct, compatible track IDs you own, not task IDs. The optional **Style influence** field accepts whole numbers from 1 to 100 on v1.1 custom generation, cover, and mashup. Leave it blank for the server default of 80. It is separate from **Audio influence** on cover and mashup.

For an image-guided song, use **Import a reference asset** and poll the original task ID. Map the completed task's `asset_id` and `asset_type` to **Generate from a reference asset**. You can reuse an available image ID. If it expires, reimport the original image and use the new ID. **Get a reference asset** and **List reference assets** are free reads. Import, song generation and lyric writing are separately priced.

[Song generation guide](https://platform.acedata.cloud/documents/acemusic-audios-integration?lang=en) · [Reference asset guide](https://platform.acedata.cloud/documents/acemusic-assets-integration?lang=en) · [Current pricing](https://platform.acedata.cloud/services/acemusic?tab=pricing) · [Detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en) · [中文使用说明](README.zh-CN.md)

Use **Make an API call** with `GET` and `/v1/models` to verify the API connection for free when the application key permits that endpoint. See the [submission packet](PUBLICATION.md) for private scenario and publication requirements.
