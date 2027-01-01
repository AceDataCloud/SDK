/**
 * Acemusic (acemusic) — generated from the platform OpenAPI spec.
 *
 * Do not edit by hand: run `python scripts/generate_providers.py`. Parameter
 * names, types, enums and required-ness all come from the live spec.
 */

import { Transport } from '../../runtime/transport';
import { TaskHandle } from '../../runtime/tasks';

import type { AcemusicAssetList, AcemusicAssetResult } from '../acemusic-assets';

function taskId(result: Record<string, unknown>): string {
  if (typeof result?.task_id === 'string') return result.task_id;
  const data = result?.data as Record<string, unknown> | undefined;
  if (data && typeof data.task_id === 'string') return data.task_id;
  return typeof result?.id === 'string' ? result.id : '';
}

export interface AcemusicGenerateOptions {
  /** generate creates new songs, upload imports one MP3 audio reference, cover reworks one owned track, and mashup blends two or three owned tracks. */
  action?: "generate" | "upload" | "cover" | "mashup";
  /** Generation supports both models. Cover and mashup use acemusic-v1.1. Omit for upload. */
  model?: "acemusic-v1.1" | "acemusic-v1";
  /** Only used by generate: false for an idea, true for supplied lyrics. */
  custom?: boolean;
  /** Creation idea. Required when custom is false. */
  prompt?: string;
  /** Lyrics for custom generation, cover or mashup. */
  lyric?: string;
  /** Musical style for custom generation, cover or mashup. Up to 1000 Unicode code points after trimming surrounding whitespace. Longer styles return style_too_long before queueing. */
  style?: string;
  /** Required for custom generation; optional for cover and mashup. */
  title?: string;
  /** Publicly downloadable HTTPS MP3 URL. Keep the link reachable until the task delivers the playback and download URL. Delivery supports external MP3 files up to 32 MiB and five public HTTPS redirects. For local, private or larger files, use the platform file upload API and provide its MP3 file_url (up to 64 MiB). Use audio_id or mashup_audio_ids for already imported or generated tracks. */
  audioUrl?: string;
  /** Optional display name for an upload. */
  name?: string;
  /** Public platform track ID owned by the caller. Required for cover; optional on upload to associate the import with an existing reference track. */
  audioId?: string;
  /** Two or three distinct, compatible, caller-owned platform track IDs. */
  mashupAudioIds?: string[];
  /** Audio reference strength for cover and mashup. Defaults to 60. */
  audioInfluence?: number;
  /** Style influence for acemusic-v1.1 custom generation, cover and mashup. Defaults to 80 when omitted. */
  styleInfluence?: number;
  /** The platform asset ID from a successful import owned by this caller. */
  assetId?: string;
  /** Reference asset type. It must match the imported asset. */
  assetType?: "midi" | "image" | "video";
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

export interface AcemusicUploadAssetOptions {
  /** Reference type. Imports accept standard MIDI, PNG/JPEG/WebP images, or MP4 video up to 60 seconds. Each type is enabled independently. */
  type: "midi" | "image" | "video";
  /** A publicly downloadable HTTPS source URL. Local files can first be uploaded to the platform file service. */
  url: string;
  /** Optional asset display name. */
  name?: string;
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

export interface AcemusicGetAssetOptions {
  /** The platform asset ID from a successful import owned by this caller. */
  id: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface AcemusicListAssetsOptions {
  /** Reference type. Imports accept standard MIDI, PNG/JPEG/WebP images, or MP4 video up to 60 seconds. Each type is enabled independently. */
  type?: "midi" | "image" | "video";
  page?: number;
  pageSize?: number;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface AcemusicLyricsOptions {
  prompt: string;
  style?: string;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface AcemusicTasksOptions {
  action: "retrieve" | "retrieve_batch" | "list";
  id?: string;
  ids?: string[];
  page?: number;
  pageSize?: number;
  /** Optional history type filter. */
  type?: "audios" | "lyrics";
  /** History page size with cursor or offset. Do not combine with page or page_size. */
  limit?: number;
  offset?: number;
  /** Inclusive creation-time lower bound, Unix seconds. */
  createdAtMin?: number;
  /** Inclusive creation-time upper bound, Unix seconds. */
  createdAtMax?: number;
  /** For list only: pass next_cursor unchanged with the same filters and limit. Omit page, page_size and nonzero offset. */
  cursor?: string;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

/** acemusic client. */
export class Acemusic {
  constructor(private transport: Transport) {}

  /** ACE Music Audios */
  async generate(options: AcemusicGenerateOptions = {}): Promise<TaskHandle> {
    const body: Record<string, unknown> = {};
    body["action"] = options.action ?? "generate";
    if (options.model !== undefined) body["model"] = options.model;
    if (options.custom !== undefined) body["custom"] = options.custom;
    if (options.prompt !== undefined) body["prompt"] = options.prompt;
    if (options.lyric !== undefined) body["lyric"] = options.lyric;
    if (options.style !== undefined) body["style"] = options.style;
    if (options.title !== undefined) body["title"] = options.title;
    if (options.audioUrl !== undefined) body["audio_url"] = options.audioUrl;
    if (options.name !== undefined) body["name"] = options.name;
    if (options.audioId !== undefined) body["audio_id"] = options.audioId;
    if (options.mashupAudioIds !== undefined) body["mashup_audio_ids"] = options.mashupAudioIds;
    if (options.audioInfluence !== undefined) body["audio_influence"] = options.audioInfluence;
    if (options.styleInfluence !== undefined) body["style_influence"] = options.styleInfluence;
    if (options.assetId !== undefined) body["asset_id"] = options.assetId;
    if (options.assetType !== undefined) body["asset_type"] = options.assetType;
    for (const [key, value] of Object.entries(options)) {
      if (!["action", "assetId", "assetType", "async", "audioId", "audioInfluence", "audioUrl", "callbackUrl", "custom", "lyric", "mashupAudioIds", "maxWait", "model", "name", "pollInterval", "prompt", "style", "styleInfluence", "title", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/acemusic/audios", { json: body })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/acemusic/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** Import one MIDI, image or video asset as a priced task where enabled. */
  async uploadAsset(options: AcemusicUploadAssetOptions): Promise<TaskHandle> {
    const body: Record<string, unknown> = {};
    body["type"] = options.type;
    body["url"] = options.url;
    if (options.name !== undefined) body["name"] = options.name;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "maxWait", "name", "pollInterval", "type", "url", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "upload";
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/acemusic/assets", { json: body })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/acemusic/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** Read one owned reference asset by its platform asset ID for free. */
  async getAsset(options: AcemusicGetAssetOptions): Promise<AcemusicAssetResult> {
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "id", "maxWait", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "retrieve";
    return (await this.transport.request('POST', "/acemusic/assets", { json: body })) as AcemusicAssetResult;
  }

  /** List owned reference assets with optional type filtering for free. */
  async listAssets(options: AcemusicListAssetsOptions = {}): Promise<AcemusicAssetList> {
    const body: Record<string, unknown> = {};
    if (options.type !== undefined) body["type"] = options.type;
    if (options.page !== undefined) body["page"] = options.page;
    if (options.pageSize !== undefined) body["page_size"] = options.pageSize;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "maxWait", "page", "pageSize", "pollInterval", "type", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "retrieve";
    return (await this.transport.request('POST', "/acemusic/assets", { json: body })) as AcemusicAssetList;
  }

  /** ACE Music Lyrics */
  async lyrics(options: AcemusicLyricsOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["prompt"] = options.prompt;
    if (options.style !== undefined) body["style"] = options.style;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "maxWait", "pollInterval", "prompt", "style", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    return (await this.transport.request('POST', "/acemusic/lyrics", { json: body })) as Record<string, unknown>;
  }

  /** ACE Music Tasks */
  async tasks(options: AcemusicTasksOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["action"] = options.action;
    if (options.id !== undefined) body["id"] = options.id;
    if (options.ids !== undefined) body["ids"] = options.ids;
    if (options.page !== undefined) body["page"] = options.page;
    if (options.pageSize !== undefined) body["page_size"] = options.pageSize;
    if (options.type !== undefined) body["type"] = options.type;
    if (options.limit !== undefined) body["limit"] = options.limit;
    if (options.offset !== undefined) body["offset"] = options.offset;
    if (options.createdAtMin !== undefined) body["created_at_min"] = options.createdAtMin;
    if (options.createdAtMax !== undefined) body["created_at_max"] = options.createdAtMax;
    if (options.cursor !== undefined) body["cursor"] = options.cursor;
    for (const [key, value] of Object.entries(options)) {
      if (!["action", "async", "callbackUrl", "createdAtMax", "createdAtMin", "cursor", "id", "ids", "limit", "maxWait", "offset", "page", "pageSize", "pollInterval", "type", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    return (await this.transport.request('POST', "/acemusic/tasks", { json: body })) as Record<string, unknown>;
  }

}
