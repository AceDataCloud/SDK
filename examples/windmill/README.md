# Windmill scripts for Ace Data Cloud

Import the Python scripts as **Common Scripts** and use the existing [Ace Data Cloud resource type](https://hub.windmill.dev/resource_types/661/ace_data_cloud).

Sign in to [Applications](https://platform.acedata.cloud/console/applications?utm_source=github&utm_medium=referral&utm_campaign=evergreen) and open **General Application**. Use your saved application key or choose **Manage Keys → Create**. Protected keys are shown only once. Save the raw value privately when issued. A masked preview cannot authenticate requests.

![API key in the General Application card](https://cdn.acedata.cloud/dvc3cg.jpg)

Store the copied key in a Windmill secret and reference that secret from the resource. Choose resources with access to the operations used by each script.

| Script | Inputs | Output |
| --- | --- | --- |
| [Retrieve a media task](https://hub.windmill.dev/scripts/ace_data_cloud/23794/retrieve-a-media-task-ace_data_cloud) · [Source](media/get_task.py) | Service, original task ID and the resource that owns it | Finish time and the native result for Suno, Nano Banana, GPT Image, Seedance, Kling, Veo, Seedream, Flux, Hailuo, Fish Audio, Wan or Luma. Re-run the lookup to check progress. |
| [Create a search brief](https://hub.windmill.dev/scripts/ace_data_cloud/23795/create-a-source-linked-search-brief-ace_data_cloud) · [Source](search/brief.py) | Query, Google Search resource, Chat Completions resource and public model ID | Source snippets and short findings. Each citation URL comes directly from a search result. |
| [Google Search](search/google_search.py) | Query, Google Search resource, result type, pagination and optional locale | Original response for web, images, news, maps, places or videos. Import the script from source into your workspace. |
| [Retrieve an ACE Music task](acemusic/) | ACE Music resource and original task ID | Group status and individual audio tracks. |

A media task may contain private asset URLs. Limit access to the Windmill run history accordingly. A finished task may include an error or partial delivery, so inspect its service-specific response before consuming an asset.

The brief calls Google Search once and calls the selected model once if usable organic snippets are available. Each service charges its normal rate. The same saved resource can be selected for both inputs if it has access to both endpoints. Use a public model ID that supports [Chat Completions](../../python/README.md). The brief uses the returned snippets and does not fetch or verify the linked pages.

The Google Search script makes one search request with automatic retries disabled. The response is suitable for a later flow step that needs the original search result. The source script only needs a search resource.

## Independent media workflows

| Product | Submit one generation | Check the original task |
| --- | --- | --- |
| Suno | [Submit Suno audio](suno/submit.py) | [Read a Suno task](suno/get_task.py) |
| Veo | [Submit a Veo video](veo/submit.py) | [Read a Veo task](veo/get_task.py) |
| Seedance | [Submit a Seedance video](seedance/submit.py) | [Read a Seedance task](seedance/get_task.py) |

Run `python3 examples/windmill/build_media_flows.py /path/to/output` from the SDK repository. Import the JSON for the product you want as an OpenFlow in your workspace. Select the existing **Ace Data Cloud** resource with access to that product, enter a public model ID and a prompt, then confirm the generation and its price. Each flow submits once and passes the returned `task_id` to its own lookup step using the same resource. It checks status once. For a pending task, run the product's lookup script with that `task_id`.
