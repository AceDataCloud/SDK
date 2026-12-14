/**
 * Magi (magi) — generated from the platform OpenAPI spec.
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

export interface MagiGenerateOptions {
  model?: "magi-2";
  prompt?: string;
  firstFrameUrl?: string;
  lastFrameUrl?: string;
  imageUrls?: string[];
  videoUrls?: string[];
  audioUrls?: string[];
  duration?: number;
  ratio?: "21:9" | "16:9" | "4:3" | "1:1" | "3:4" | "9:16" | "adaptive";
  resolution?: "1080p";
  generateAudio?: boolean;
  enhancePrompt?: boolean;
  seed?: number;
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

export interface MagiTasksOptions {
  action?: "retrieve" | "retrieve_batch";
  id?: string;
  traceId?: string;
  ids?: string[];
  traceIds?: string[];
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

/** magi client. */
export class Magi {
  constructor(private transport: Transport) {}

  /** Generate a MAGI video */
  async generate(options: MagiGenerateOptions = {}): Promise<TaskHandle> {
    const body: Record<string, unknown> = {};
    body["model"] = options.model ?? "magi-2";
    if (options.prompt !== undefined) body["prompt"] = options.prompt;
    if (options.firstFrameUrl !== undefined) body["first_frame_url"] = options.firstFrameUrl;
    if (options.lastFrameUrl !== undefined) body["last_frame_url"] = options.lastFrameUrl;
    if (options.imageUrls !== undefined) body["image_urls"] = options.imageUrls;
    if (options.videoUrls !== undefined) body["video_urls"] = options.videoUrls;
    if (options.audioUrls !== undefined) body["audio_urls"] = options.audioUrls;
    body["duration"] = options.duration ?? 5;
    body["ratio"] = options.ratio ?? "16:9";
    body["resolution"] = options.resolution ?? "1080p";
    body["generate_audio"] = options.generateAudio ?? true;
    if (options.enhancePrompt !== undefined) body["enhance_prompt"] = options.enhancePrompt;
    if (options.seed !== undefined) body["seed"] = options.seed;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioUrls", "callbackUrl", "duration", "enhancePrompt", "firstFrameUrl", "generateAudio", "imageUrls", "lastFrameUrl", "maxWait", "model", "pollInterval", "prompt", "ratio", "resolution", "seed", "videoUrls", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/magi/videos", { json: body })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/magi/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** Retrieve a MAGI video task */
  async tasks(options: MagiTasksOptions = {}): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["action"] = options.action ?? "retrieve";
    if (options.id !== undefined) body["id"] = options.id;
    if (options.traceId !== undefined) body["trace_id"] = options.traceId;
    if (options.ids !== undefined) body["ids"] = options.ids;
    if (options.traceIds !== undefined) body["trace_ids"] = options.traceIds;
    for (const [key, value] of Object.entries(options)) {
      if (!["action", "async", "callbackUrl", "id", "ids", "maxWait", "pollInterval", "traceId", "traceIds", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    return (await this.transport.request('POST', "/magi/tasks", { json: body })) as Record<string, unknown>;
  }

}
