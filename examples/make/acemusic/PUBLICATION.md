# ACE Music Make publication

This app has a source manifest. Its Make app ID, zone, version, invite link, review status, and directory listing are pending confirmation with the publisher.

- **Directory name** · ACE Music
- **Description** · Generate songs or lyrics, import reference audio, and retrieve original task results with ACE Music through the Ace Data Cloud API.
- **Service documentation** · [ACE Music API](https://github.com/AceDataCloud/ACEMusicAPI) and [Make app instructions](README.md)
- **API routes** · `/acemusic/audios`, `/acemusic/tasks`, `/acemusic/assets`, and `/acemusic/lyrics`
- **Connection** · Read one page of ACE Music task history and redact the connection request's Authorization header and response body from logs.

Pair the source with the intended private app and record its zone, organization/team, version, and deployed commit. Exercise each module with synthetic inputs, including the first and next pages of task and asset lists and one API-error scenario. Start with the connection, the universal module's `GET /v1/models` if permitted, and a known task owned by the application. For a separately approved paid run, verify the original task ID, terminal state, completed outputs, and matching usage charge.

Record scenario URLs and recent sanitized execution IDs in the review packet. Use the actual invite URL and the exact installed version for the [Make Community publisher form](https://f.make.com/submit-your-app) or [technical review](https://developers.make.com/custom-apps-documentation/app-review/request-app-review). [Submission fields](../COMMUNITY_SUBMISSION.md)
