# Google SERP by Ace Data Cloud for Make

[中文](README.zh-CN.md)

This standalone Make Apps Editor app returns one page of Google web, image, news, map, place, or video results per execution. It provides mappable result arrays, related searches, and API cost when returned.

1. Follow the [private Make app setup](../README.md#set-up-a-private-testing-app) with a dedicated Google SERP app in the intended zone. Use the actual app ID and version in this directory's `makecomapp.json`.
2. Connect a raw [Ace Data Cloud application API key](https://platform.acedata.cloud/console/applications?utm_source=make&utm_medium=integration&utm_campaign=evergreen) that permits `/v1/models` and `/serp/google`. Paste the key in the Make connection's password field without `Bearer`. Verify it using **Make an API call** with the free `GET /v1/models` request.
3. Add **Get Google search results**. Enter a query and choose the result type. Set optional country, language, and time filters, or image size for image results. To retrieve a different page, set **Page number** explicitly.
4. Map a result array into your next module. For example, choose **Web** and map **Organic web results** into a Make Iterator to process titles, links, and snippets individually. A successful response may have empty result arrays. No further pages are fetched automatically.

The action makes one `POST /serp/google` request per execution. It is billable under the [current Ace Data Cloud price](https://platform.acedata.cloud/models?utm_source=make&utm_medium=integration&utm_campaign=evergreen); Make operations have separate costs. Check request history before manually retrying an uncertain request. The Make install link and listing are pending.

Enable **Resolve Google redirect links** only when you need destination web addresses in result `link` fields. It defaults to `false`. Resolution runs in parallel and waits at most 2 seconds per page; timed-out or unresolved entries keep their original links. This does not fetch further result pages.

[Google SERP guide](https://platform.acedata.cloud/documents/serp-google?lang=en) · [Detailed API key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en) · [Publication packet](PUBLICATION.md)
