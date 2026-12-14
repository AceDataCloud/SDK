/**
 * NanoBanana (nano-banana) — generated from the platform OpenAPI spec.
 *
 * Do not edit by hand: run `python scripts/generate_providers.py`. Parameter
 * names, types, enums and required-ness all come from the live spec.
 */

import { Transport } from '../../runtime/transport';
import { TaskHandle } from '../../runtime/tasks';


function taskId(result: Record<string, unknown>): string {
  if (typeof result?.task_id === 'string') return result.task_id;
  const data = result?.data as Record<string, unknown> | undefined;
  if (data && typeof data.task_id === 'string') return data.task_id;
  return typeof result?.id === 'string' ? result.id : '';
}

export interface NanoBananaGenerateOptions {
  /** Image operation type. If it is `generate`, then generate an image based on the prompt; if it is `edit`, then edit the image based on the prompt and `image_urls`. */
  action: "generate" | "edit";
  /** Prompts for generating images. */
  prompt: string;
  /** The number of images to be generated or edited supports 1 to 4, with a default of 1. If some images fail to generate, the corresponding `data` only contains the successfully generated images and charges based on the number of successful ones. */
  count?: number;
  /** Models used for generating images. If not specified, the default is `nano-banana`. `nano-banana-2-lite` is an alias for `gemini-3.1-flash-lite-image` (only 1K, fast generation speed), `nano-banana-2` is an alias for `gemini-3.1-flash-image` (provides professional-level quality at flash speed), `nano-banana-2.1` supports 1K, 2K, and 4K generation and editing; `nano-banana-3` additionally supports 8K, `nano-banana-pro` is an alias for `gemini-3-pro-image`, and `nano-banana` is an alias for `gemini-2.5-flash-image`. Models with the `:official` suffix (`nano-banana:official`, `nano-banana-2-lite:official`, `nano-banana-2:official`, `nano-banana-pro:official`) are provided through official channels, offering better image quality and stability, with different billing. */
  model?: "nano-banana" | "nano-banana-2-lite" | "nano-banana-2" | "nano-banana-2.1" | "nano-banana-3" | "nano-banana-pro" | "nano-banana:official" | "nano-banana-2-lite:official" | "nano-banana-2:official" | "nano-banana-pro:official";
  /** Link to the image that needs to be edited. It can be an accessible http or https URL, or a Base64 encoded image string in the format `data:image/png;base64,iVBORw0KG...`. Each image must not exceed 10MB in size. This parameter is required when `action` is `edit`. */
  imageUrls?: string[];
  /** Only nano-banana-3 supports this parameter. auto lets the model choose the background, opaque uses an opaque background, and transparent generates a PNG with an Alpha channel. */
  background?: "auto" | "opaque" | "transparent";
  /** Only nano-banana-3 supports this parameter. When true, request one layer set (count=1). data returns the base image followed by transparent foregrounds, billed once at the selected resolution. Combine with auto or opaque background. */
  layers?: boolean;
  /** Resolution of generated images. Defaults to `1K`; available resolutions depend on the model. If this parameter is specified, images will be generated at the specified resolution regardless of whether the `action` is `generate` or `edit` (smaller reference images can be redrawn at a higher resolution); if not specified, the default value of `1K` will be used. `nano-banana` and `nano-banana-2-lite` only support `1K`; `nano-banana-2`, `nano-banana-2.1`, `nano-banana-3`, and `nano-banana-pro` support `1K`, `2K`, and `4K`. For `nano-banana-2` and `nano-banana-3`, `1K` and `2K` cost 0.28 Credits per successful image. At `4K`, `nano-banana-2` costs 0.33 Credits and `nano-banana-3` costs 0.44 Credits per successful image. Only `nano-banana-3` supports `8K`, at 0.71 Credits per successful image. */
  resolution?: "1K" | "2K" | "4K" | "8K";
  /** Output image aspect ratio. For edits on every Nano Banana model, omit this field to let the model use the reference image's frame; exact pixel dimensions depend on the model. `resolution` independently selects the resolution tier. Explicit `auto` selects the closest supported preset from the prompt's ratio, orientation or layout. Without a frame instruction, generation uses the default frame and editing uses the reference-image frame strategy. Edit prompts asking only for higher clarity or 2K also use that strategy. A specific ratio such as `16:9` selects that frame; changing it when editing may redraw the image. Available ratios depend on the model. `nano-banana-3` also supports `1:4`, `4:1`, `1:8`, and `8:1`. */
  aspectRatio?: "auto" | "1:1" | "3:2" | "2:3" | "16:9" | "9:16" | "4:3" | "3:4" | "21:9" | "5:4" | "4:5" | "1:4" | "4:1" | "1:8" | "8:1";
  /** Submit asynchronously and poll. Defaults to true. */
  async?: boolean;
  /** Wait for completion before returning the handle. */
  wait?: boolean;
  pollInterval?: number;
  maxWait?: number;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

/** nano-banana client. */
export class NanoBanana {
  constructor(private transport: Transport) {}

  /** Nano Banana image generation and editing. Models: nano-banana, nano-banana-2, nano-banana-2.1, nano-banana-3, nano-banana-pro. */
  async generate(options: NanoBananaGenerateOptions): Promise<TaskHandle> {
    const body: Record<string, unknown> = {};
    body["action"] = options.action;
    body["prompt"] = options.prompt;
    body["count"] = options.count ?? 1;
    if (options.model !== undefined) body["model"] = options.model;
    if (options.imageUrls !== undefined) body["image_urls"] = options.imageUrls;
    if (options.background !== undefined) body["background"] = options.background;
    if (options.layers !== undefined) body["layers"] = options.layers;
    if (options.resolution !== undefined) body["resolution"] = options.resolution;
    if (options.aspectRatio !== undefined) body["aspect_ratio"] = options.aspectRatio;
    for (const [key, value] of Object.entries(options)) {
      if (!["action", "aspectRatio", "async", "background", "callbackUrl", "count", "imageUrls", "layers", "maxWait", "model", "pollInterval", "prompt", "resolution", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/nano-banana/images", { json: body })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/nano-banana/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

}
