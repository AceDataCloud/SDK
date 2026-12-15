/**
 * Wan (wan) — generated from the platform OpenAPI spec.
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

export interface WanGenerateOptions {
  /** Wan Videos Model */
  model: "wan2.6-i2v" | "wan2.6-r2v" | "wan2.6-i2v-flash" | "wan2.6-t2v" | "wan3.0-video" | "happywan" | "happywan-prime" | "wan3.0-video-prime" | "wan2.6-r2v-flash" | "wan2.7-t2v" | "wan2.7-i2v" | "wan2.7-r2v" | "wan2.7-videoedit";
  /** Wan Videos Audio */
  audio?: boolean;
  /** Wan Videos Prompt Extend */
  promptExtend?: boolean;
  /** Wan Videos Action */
  action?: "text2video" | "image2video";
  /** Wan Videos Resolution */
  resolution?: "480P" | "720P" | "1080P";
  /** Wan Videos Shot Type */
  shotType?: "single" | "multi";
  /** Wan Videos Duration */
  duration?: number;
  /** Wan Videos Prompt */
  prompt?: string;
  /** Wan Videos Negative Prompt */
  negativePrompt?: string;
  /** Wan Videos Size */
  size?: string;
  /** Wan Videos Audio Url */
  audioUrl?: string;
  /** Wan Videos Reference Video Urls */
  referenceVideoUrls?: string[];
  /** Wan Videos Image Url */
  imageUrl?: string;
  /** Wan Videos Media */
  media?: Array<Record<string, unknown>>;
  /** Wan Videos Ratio */
  ratio?: "adaptive" | "16:9" | "4:3" | "1:1" | "3:4" | "9:16" | "21:9";
  /** Wan Videos Seed */
  seed?: number;
  /** Wan Videos Watermark */
  watermark?: boolean;
  /** Wan Videos Reference Task Type */
  referenceTaskType?: "auto" | "reference" | "edit" | "extend";
  /** Wan Videos Return Last Frame */
  returnLastFrame?: boolean;
  /** Wan Videos Output Format */
  outputFormat?: "mp4" | "mov";
  /** Wan 2.7 video editing. Use origin to retain the source audio. */
  audioSetting?: "auto" | "origin";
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

/** wan client. */
export class Wan {
  constructor(private transport: Transport) {}

  /** Wan Videos */
  async generate(options: WanGenerateOptions): Promise<TaskHandle> {
    const body: Record<string, unknown> = {};
    body["model"] = options.model;
    body["audio"] = options.audio ?? false;
    body["prompt_extend"] = options.promptExtend ?? false;
    body["action"] = options.action ?? "text2video";
    if (options.resolution !== undefined) body["resolution"] = options.resolution;
    if (options.shotType !== undefined) body["shot_type"] = options.shotType;
    if (options.duration !== undefined) body["duration"] = options.duration;
    if (options.prompt !== undefined) body["prompt"] = options.prompt;
    if (options.negativePrompt !== undefined) body["negative_prompt"] = options.negativePrompt;
    if (options.size !== undefined) body["size"] = options.size;
    if (options.audioUrl !== undefined) body["audio_url"] = options.audioUrl;
    if (options.referenceVideoUrls !== undefined) body["reference_video_urls"] = options.referenceVideoUrls;
    if (options.imageUrl !== undefined) body["image_url"] = options.imageUrl;
    if (options.media !== undefined) body["media"] = options.media;
    if (options.ratio !== undefined) body["ratio"] = options.ratio;
    if (options.seed !== undefined) body["seed"] = options.seed;
    body["watermark"] = options.watermark ?? false;
    if (options.referenceTaskType !== undefined) body["reference_task_type"] = options.referenceTaskType;
    body["return_last_frame"] = options.returnLastFrame ?? false;
    if (options.outputFormat !== undefined) body["output_format"] = options.outputFormat;
    if (options.audioSetting !== undefined) body["audio_setting"] = options.audioSetting;
    for (const [key, value] of Object.entries(options)) {
      if (!["action", "async", "audio", "audioSetting", "audioUrl", "callbackUrl", "duration", "imageUrl", "maxWait", "media", "model", "negativePrompt", "outputFormat", "pollInterval", "prompt", "promptExtend", "ratio", "referenceTaskType", "referenceVideoUrls", "resolution", "returnLastFrame", "seed", "shotType", "size", "wait", "watermark"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/wan/videos", { json: body })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/wan/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

}
