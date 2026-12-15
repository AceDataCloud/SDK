/**
 * Suno (suno) — generated from the platform OpenAPI spec.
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

export interface SunoGenerateOptions {
  /** Lyrics for custom generation, up to 5000 characters. For replace_section, pass the new lyrics for the selected interval only. Matching lyrics in prompt are recommended. */
  lyric?: string;
  /** Select a V6 song model for new integrations. The API defaults to chirp-v6. Existing IDs keep their original price. Remaster can omit the model. */
  model?: "chirp-v6" | "chirp-v6-wild" | "chirp-v6-mini" | "chirp-v6.1" | "chirp-v6.1-wild" | "chirp-v5-5" | "chirp-v5" | "chirp-v4-5-plus" | "chirp-v4-5" | "chirp-v4" | "chirp-v3-5" | "chirp-v3-0";
  /** Music style description, up to 1000 characters. Also accepted for add_stem. */
  style?: string;
  /** Custom song title, up to 100 characters. Optional for add_stem; required for adjust_speed. */
  title?: string;
  /** Types of operations for generating music. `generate`: Generate audio based on prompts; `extend`: Continue generating based on existing audio; `concat`: Stitch existing audio clips into a complete track; `cover`: Copy the musical style of an existing track and reinterpret it; `upload_cover`: Style cover of uploaded audio; `upload_extend`: Extend and continue generating uploaded audio; `artist_consistency`: Sing new songs in the style of a specified artist (Persona); `artist_consistency_vox`: Sing new songs in the style of a specified artist using VOX mode; `stems`: Separate the song into vocal and accompaniment tracks; `all_stems`: Separate the song into all independent tracks (vocals, drums, bass, other instruments); `replace_section`: Replace segments within a specified time period; `underpainting`: Generate and add AI accompaniment to the uploaded vocal track; `overpainting`: Generate and add AI vocals to the uploaded accompaniment track; `samples`: Add AI samples to the uploaded audio within a specified time period; `remaster`: Remaster existing audio to enhance sound quality; `mashup`: Mix and stitch multiple songs into one track; `inspo`: Generate new music inspired by 1 to 4 reference audio segments. */
  action?: "generate" | "extend" | "upload_extend" | "upload_cover" | "concat" | "cover" | "artist_consistency" | "artist_consistency_vox" | "stems" | "all_stems" | "replace_section" | "underpainting" | "overpainting" | "remaster" | "mashup" | "samples" | "inspo";
  /** Whether to enable the custom mode flag. If `true`, the audio will be generated based on the lyrics; otherwise, it will be generated based on the prompts. */
  custom?: boolean;
  /** For replace_section, use local new lyrics for the selected interval, preferably matching lyric, not inspiration or style text; this does not guarantee word-for-word singing. For ordinary inspiration generation (`custom` is `false`), the prompt must not exceed 500 characters. Ordinary custom generation uses lyric and style. For add_stem, this optional field describes the track to add. */
  prompt?: string;
  /** Audio ID used for generating additional audio based on existing audio. This field is required when `action` is `extend` or `concat`. */
  audioId?: string;
  /** Target length of the generated track in seconds, given as an integer, typically between 10 and 360. It is mainly used for generation in custom mode (`custom` is `true`); some models or actions may not support it, in which case the value is ignored or an error is returned. It is a target only — the finished length is reported by the `duration` field in the response and may differ slightly. */
  duration?: number;
  /** The "Weirdness" advanced parameter in the Suno official custom mode has a value range of 0 to 1, with higher values resulting in more creative and experimental outputs. It is only effective in custom mode. */
  weirdness?: number;
  /** A list of reference audio URLs for inspiration, requiring 1 to 4 publicly accessible audio addresses. This field is mandatory when `action` is `inspo`. */
  audioUrls?: string[];
  /** Singer style or cloned voice Persona ID for generation and cover / upload_cover. For a private voice, first upload the source to /suno/upload with the same persona_id, then use the returned audio_id on the same channel. No vocal_gender is required. */
  personaId?: string;
  /** Continue generating from the specified time point (seconds) of the existing audio. For example, 213.5 means to continue from 3 minutes and 33.5 seconds. */
  continueAt?: number;
  /** Add the end time of the sample for the uploaded audio, which must be less than the total duration of the song. */
  samplesEnd?: number;
  /** The weight of the uploaded reference audio, with a value range from 0 to 1, where a higher value indicates greater reliance on the reference audio. This only takes effect during the cover operation. */
  audioWeight?: number;
  /** Pure accompaniment mode (no lyrics), default is `false`. When set to `true`, the lyrics filled in above will be ignored. */
  instrumental?: boolean;
  /** Prompts for automatically generating lyrics, effective only when `custom` is `true` and `lyric` is empty. */
  lyricPrompt?: Record<string, unknown>;
  /** Vocal gender preference, 'm' or 'f'. */
  vocalGender?: string;
  /** Add a default start time for the uploaded audio sample, with a default value of 0. */
  samplesStart?: number;
  /** No fixed character limit is currently enforced; keep it concise. Styles or genres to exclude in custom mode (`custom` is `true`); overly long input may still fail. */
  negativeTags?: string;
  /** The "Style Influence" advanced parameter in the Suno official custom mode has a value range of 0 to 1, with higher values being closer to the selected style. It is only effective in custom mode. */
  styleInfluence?: number;
  /** Audio ID list for mixing and mashup. This field is required when `action` is `mashup`. */
  mashupAudioIds?: string[];
  /** Add the end time of the AI voice to the uploaded audio, which must be less than the total duration of the song. */
  overpaintingEnd?: number;
  /** Add the end time for the AI accompaniment to the uploaded audio, which must be less than the total duration of the song. */
  underpaintingEnd?: number;
  /** Set the default start time for the AI voice of the uploaded audio to 0. */
  overpaintingStart?: number;
  /** Remaster-only variation intensity: subtle, normal or high. Defaults to normal. */
  variationCategory?: string;
  /** When `action` is `replace_section`, specify the end time (in seconds) of the segment to be replaced. */
  replaceSectionEnd?: number;
  /** Set the default start time for the AI accompaniment added to the uploaded audio, with a default value of 0. */
  underpaintingStart?: number;
  /** When `action` is `replace_section`, specify the start time (in seconds) of the segment to be replaced. */
  replaceSectionStart?: number;
  /** For replace_section, full_song (default) stitches both candidates and returns 2 complete songs without another concat; their duration is not guaranteed to match the source. candidates returns 2 unstitched replacements; select a candidate and call concat. For another edit, use the selected complete song ID and recheck the interval. */
  replaceSectionResultMode?: "candidates" | "full_song";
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

export interface SunoPersonaOptions {
  /** Names of singer styles. */
  name: string;
  /** Used to create generated song IDs in the style of the singer. */
  audioId: string;
  /** The end time of the vocal segment in the audio (seconds). */
  vocalEnd?: number;
  /** A textual description of the singer's style. */
  description?: string;
  /** The starting time (in seconds) of the vocal segment in the audio. */
  vocalStart?: number;
  /** Used to generate audio IDs in the style of new singers (vocal reference audio). */
  voxAudioId?: string;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoMp4Options {
  /** Used to obtain the song ID for the corresponding MP4 of the song. */
  audioId: string;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoVoicesOptions {
  /** Publicly accessible URL for audio files used to create sound. Must be in MP3 or WAV format, at least 10 seconds long, and must contain clear human voice of a single speaker, without background noise or background music. */
  audioUrl: string;
  /** Custom voice personality name. */
  name?: string;
  /** Description information for custom voice personality. */
  description?: string;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoTimingOptions {
  /** Need to obtain the audio ID for timing/caption data, which is the generated Suno song ID. */
  audioId: string;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoVoxOptions {
  /** The source audio ID used to extract human voice, which is the unique identifier of the Suno audio segment to be processed. */
  audioId: string;
  /** End time point for vocal extraction (unit: seconds). */
  vocalEnd?: number;
  /** The starting time point for vocal extraction (unit: seconds). */
  vocalStart?: number;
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

export interface SunoWavOptions {
  /** Used to obtain the existing audio ID of WAV format audio. */
  audioId: string;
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

export interface SunoMidiOptions {
  /** The source audio ID for generating MIDI will extract MIDI content based on the existing audio. */
  audioId: string;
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

export interface SunoStyleOptions {
  /** Style prompts that need optimization. */
  prompt: string;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoLyricsOptions {
  /** The model used for generating lyrics has a default value of `default`, with optional values including `default` and `remi-v1`. */
  model: "default" | "remi-v1";
  /** Prompts for generating lyrics, describing the desired theme or style of the lyrics. */
  prompt: Record<string, unknown>;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoMashupLyricsOptions {
  /** The first paragraph of lyrics content used for mixed generation. */
  lyricsA: string;
  /** The content of the second verse for mixed-generated lyrics. */
  lyricsB: string;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoUploadOptions {
  /** The CDN address (URL) for the custom audio file to be uploaded. */
  audioUrl: string;
  /** Optional voice Persona ID for standard uploads only. Associate the source audio with this voice before upload_cover; use the returned audio_id and the same persona_id on the same channel. */
  personaId?: string;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoMp3Options {
  /** Suno Mp3 Audio Id */
  audioId: string;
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

export interface SunoAvailabilityOptions {
  /** Suno audio ID from a completed task, not the task ID. */
  audioId?: string;
  /** Persona ID; use its original application, caller identity and a supported route. Supply exactly one ID. */
  personaId?: string;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoCreateCustomModelOptions {
  /** Suno Custom Models Name */
  name: string;
  /** Suno Custom Models Audio Urls */
  audioUrls: string[];
  idempotencyKey?: string;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoGenerateWithCustomModelOptions {
  /** Suno Custom Models Id */
  id: string;
  /** Suno Custom Models Lyric */
  lyric?: string;
  /** Suno Custom Models Lyric Prompt */
  lyricPrompt?: string;
  /** Suno Custom Models Style */
  style?: string;
  /** Suno Custom Models Negative Tags */
  negativeTags?: string;
  /** Suno Custom Models Title */
  title?: string;
  /** Suno Custom Models Instrumental */
  instrumental?: boolean;
  vocalGender?: "f" | "m";
  weirdness?: number;
  styleInfluence?: number;
  duration?: number;
  /** Submit asynchronously and poll. The API default applies when omitted. */
  async?: boolean;
  /** Wait for completion before returning the handle. */
  wait?: boolean;
  pollInterval?: number;
  maxWait?: number;
  callbackUrl?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoGetCustomModelOptions {
  id: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoListCustomModelsOptions {
  limit?: number;
  offset?: number;
  status?: "queued" | "uploading" | "training" | "ready" | "failed" | "archived";
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoArchiveCustomModelOptions {
  id: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoCreateProjectOptions {
  /** Suno Projects Param Create Title */
  title: string;
  /** Caller-supplied key for this project operation. Reuse it with the original payload. */
  idempotencyKey: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoGetProjectOptions {
  /** Suno Projects Param Id */
  id: string;
  /** Caller-supplied key for this project operation. Reuse it with the original payload. */
  idempotencyKey?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoSaveProjectOptions {
  /** Suno Projects Param Id */
  id: string;
  /** Suno Projects Param State */
  state: Record<string, unknown>;
  /** Caller-supplied key for this project operation. Reuse it with the original payload. */
  idempotencyKey: string;
  /** Suno Projects Initial Save */
  versionId?: string;
  /** Suno Projects Param Save Title */
  title?: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoUploadProjectAudioOptions {
  /** Suno Projects Param Id */
  id: string;
  /** Suno Projects Param Version Id */
  versionId: string;
  /** Suno Projects Param Audio Url */
  audioUrl: string;
  /** Caller-supplied key for this project operation. Reuse it with the original payload. */
  idempotencyKey: string;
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

export interface SunoAddProjectTrackOptions {
  /** Suno Projects Param Id */
  id: string;
  /** Suno Projects Param Version Id */
  versionId: string;
  /** Suno Projects Param Audio Id */
  audioId: string;
  /** Caller-supplied key for this project operation. Reuse it with the original payload. */
  idempotencyKey: string;
  /** Suno Projects Param Track Name */
  name?: string;
  /** Suno Projects Param Add Start Beats */
  startBeats?: number;
  /** Suno Projects Param Add End Beats */
  endBeats?: number;
  /** Suno Projects Param Gain */
  gain?: number;
  /** Suno Projects Param Add Title */
  title?: string;
  /** Suno Projects Param Color */
  color?: string;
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

export interface SunoGenerateProjectTrackOptions {
  /** Suno Projects Param Id */
  id: string;
  /** Suno Projects Param Version Id */
  versionId: string;
  /** Suno Projects Param Source Audio Id */
  sourceAudioId: string;
  /** Suno Projects Param Model */
  model: "chirp-v6" | "chirp-v6-wild" | "chirp-v6-mini" | "chirp-v6.1" | "chirp-v6.1-wild" | "chirp-v5-5" | "chirp-v5" | "chirp-v4-5-plus" | "chirp-v4-5" | "chirp-v4" | "chirp-v3-5" | "chirp-v3-0";
  /** Suno Projects Param Start Seconds */
  startSeconds: number;
  /** Suno Projects Param End Seconds */
  endSeconds: number;
  /** Suno Projects Param Render Audio Id */
  renderAudioId: string;
  /** Suno Projects Param Stem Control Tags */
  stemControlTags: string;
  /** Caller-supplied key for this project operation. Reuse it with the original payload. */
  idempotencyKey: string;
  /** Suno Projects Param Candidate Title */
  title?: string;
  /** Suno Projects Param Tags */
  tags?: string;
  /** Suno Projects Param Generate Prompt */
  prompt?: string;
  /** Suno Projects Param Negative Tags */
  negativeTags?: string;
  /** Suno Projects Param Instrumental */
  instrumental?: boolean;
  /** Suno Projects Param Vocal Gender */
  vocalGender?: "f" | "m" | "unspecified";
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

export interface SunoReplaceProjectSectionOptions {
  /** Suno Projects Param Id */
  id: string;
  /** Suno Projects Param Version Id */
  versionId: string;
  /** Suno Projects Param Source Audio Id */
  sourceAudioId: string;
  /** Suno Projects Param Model */
  model: "chirp-v6" | "chirp-v6-wild" | "chirp-v6-mini" | "chirp-v6.1" | "chirp-v6.1-wild" | "chirp-v5-5" | "chirp-v5" | "chirp-v4-5-plus" | "chirp-v4-5" | "chirp-v4" | "chirp-v3-5" | "chirp-v3-0";
  /** Suno Projects Param Start Seconds */
  startSeconds: number;
  /** Suno Projects Param End Seconds */
  endSeconds: number;
  /** Caller-supplied key for this project operation. Reuse it with the original payload. */
  idempotencyKey: string;
  /** Suno Projects Param Candidate Title */
  title?: string;
  /** Suno Projects Param Tags */
  tags?: string;
  /** Suno Projects Param Replace Prompt */
  prompt?: string;
  /** Suno Projects Param Replacement Lyrics */
  replacementLyrics?: string;
  /** Suno Projects Param Fixed */
  fixed?: boolean;
  /** Suno Projects Param Negative Tags */
  negativeTags?: string;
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

export interface SunoCommitProjectCandidateOptions {
  /** Suno Projects Param Id */
  id: string;
  /** Suno Projects Param Version Id */
  versionId: string;
  /** Suno Projects Param Operation Id */
  operationId: string;
  /** Suno Projects Param Candidate Id */
  candidateId: string;
  /** Suno Projects Candidate Placement */
  trackId: string;
  /** Caller-supplied key for this project operation. Reuse it with the original payload. */
  idempotencyKey: string;
  /** Suno Projects Param Commit Start Beats */
  startBeats?: number;
  /** Suno Projects Param Commit End Beats */
  endBeats?: number;
  /** Suno Projects Param Clip Name */
  name?: string;
  /** Suno Projects Param Gain */
  gain?: number;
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

export interface SunoRemoveProjectTrackOptions {
  /** Suno Projects Param Id */
  id: string;
  /** Suno Projects Param Version Id */
  versionId: string;
  /** Suno Projects Param Remove Track Id */
  trackId: string;
  /** Caller-supplied key for this project operation. Reuse it with the original payload. */
  idempotencyKey: string;
  /** Any parameter added upstream before the SDK is regenerated. */
  [key: string]: unknown;
}

export interface SunoRenderProjectOptions {
  /** Suno Projects Param Id */
  id: string;
  /** Suno Projects Param Version Id */
  versionId: string;
  /** Suno Projects Param Render Title */
  title: string;
  /** Caller-supplied key for this project operation. Reuse it with the original payload. */
  idempotencyKey: string;
  /** Suno Projects Param Render Lyrics */
  lyrics?: string;
  /** Suno Projects Param Tags */
  tags?: string;
  /** Suno Projects Param Render Start Beats */
  startBeats?: number;
  /** Suno Projects Param Render End Beats */
  endBeats?: number;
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

/** suno client. */
export class Suno {
  constructor(private transport: Transport) {}

  /** Suno AI music generation API, generates 2 songs per request with extension support. */
  async generate(options: SunoGenerateOptions = {}): Promise<TaskHandle> {
    const body: Record<string, unknown> = {};
    if (options.lyric !== undefined) body["lyric"] = options.lyric;
    if (options.model !== undefined) body["model"] = options.model;
    if (options.style !== undefined) body["style"] = options.style;
    if (options.title !== undefined) body["title"] = options.title;
    if (options.action !== undefined) body["action"] = options.action;
    if (options.custom !== undefined) body["custom"] = options.custom;
    if (options.prompt !== undefined) body["prompt"] = options.prompt;
    if (options.audioId !== undefined) body["audio_id"] = options.audioId;
    if (options.duration !== undefined) body["duration"] = options.duration;
    if (options.weirdness !== undefined) body["weirdness"] = options.weirdness;
    if (options.audioUrls !== undefined) body["audio_urls"] = options.audioUrls;
    if (options.personaId !== undefined) body["persona_id"] = options.personaId;
    if (options.continueAt !== undefined) body["continue_at"] = options.continueAt;
    if (options.samplesEnd !== undefined) body["samples_end"] = options.samplesEnd;
    if (options.audioWeight !== undefined) body["audio_weight"] = options.audioWeight;
    if (options.instrumental !== undefined) body["instrumental"] = options.instrumental;
    if (options.lyricPrompt !== undefined) body["lyric_prompt"] = options.lyricPrompt;
    if (options.vocalGender !== undefined) body["vocal_gender"] = options.vocalGender;
    if (options.samplesStart !== undefined) body["samples_start"] = options.samplesStart;
    if (options.negativeTags !== undefined) body["negative_tags"] = options.negativeTags;
    if (options.styleInfluence !== undefined) body["style_influence"] = options.styleInfluence;
    if (options.mashupAudioIds !== undefined) body["mashup_audio_ids"] = options.mashupAudioIds;
    if (options.overpaintingEnd !== undefined) body["overpainting_end"] = options.overpaintingEnd;
    if (options.underpaintingEnd !== undefined) body["underpainting_end"] = options.underpaintingEnd;
    if (options.overpaintingStart !== undefined) body["overpainting_start"] = options.overpaintingStart;
    if (options.variationCategory !== undefined) body["variation_category"] = options.variationCategory;
    if (options.replaceSectionEnd !== undefined) body["replace_section_end"] = options.replaceSectionEnd;
    if (options.underpaintingStart !== undefined) body["underpainting_start"] = options.underpaintingStart;
    if (options.replaceSectionStart !== undefined) body["replace_section_start"] = options.replaceSectionStart;
    if (options.replaceSectionResultMode !== undefined) body["replace_section_result_mode"] = options.replaceSectionResultMode;
    for (const [key, value] of Object.entries(options)) {
      if (!["action", "async", "audioId", "audioUrls", "audioWeight", "callbackUrl", "continueAt", "custom", "duration", "instrumental", "lyric", "lyricPrompt", "mashupAudioIds", "maxWait", "model", "negativeTags", "overpaintingEnd", "overpaintingStart", "personaId", "pollInterval", "prompt", "replaceSectionEnd", "replaceSectionResultMode", "replaceSectionStart", "samplesEnd", "samplesStart", "style", "styleInfluence", "title", "underpaintingEnd", "underpaintingStart", "variationCategory", "vocalGender", "wait", "weirdness"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/suno/audios", { json: body })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/suno/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** Suno singer style API, set song style based on a generated song ID. */
  async persona(options: SunoPersonaOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["name"] = options.name;
    body["audio_id"] = options.audioId;
    if (options.vocalEnd !== undefined) body["vocal_end"] = options.vocalEnd;
    if (options.description !== undefined) body["description"] = options.description;
    if (options.vocalStart !== undefined) body["vocal_start"] = options.vocalStart;
    if (options.voxAudioId !== undefined) body["vox_audio_id"] = options.voxAudioId;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioId", "callbackUrl", "description", "maxWait", "name", "pollInterval", "vocalEnd", "vocalStart", "voxAudioId", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    return (await this.transport.request('POST', "/suno/persona", { json: body })) as Record<string, unknown>;
  }

  /** Suno MP4 API, get MP4 file link via audio_id. */
  async mp4(options: SunoMp4Options): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["audio_id"] = options.audioId;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioId", "callbackUrl", "maxWait", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    return (await this.transport.request('POST', "/suno/mp4", { json: body })) as Record<string, unknown>;
  }

  /** Suno Voice Clone API. Create a custom voice persona from an uploaded audio file for voice cloning in music generation. */
  async voices(options: SunoVoicesOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["audio_url"] = options.audioUrl;
    if (options.name !== undefined) body["name"] = options.name;
    if (options.description !== undefined) body["description"] = options.description;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioUrl", "callbackUrl", "description", "maxWait", "name", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    return (await this.transport.request('POST', "/suno/voices", { json: body })) as Record<string, unknown>;
  }

  /** Suno timeline API, get lyrics and audio timeline of generated music. */
  async timing(options: SunoTimingOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["audio_id"] = options.audioId;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioId", "callbackUrl", "maxWait", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    return (await this.transport.request('POST', "/suno/timing", { json: body })) as Record<string, unknown>;
  }

  /** Suno vocal/instrumental stems API. Pass an audio_id to asynchronously produce vocal-only and instrumental-only stem files for remixing and creative reuse. */
  async vox(options: SunoVoxOptions): Promise<TaskHandle> {
    const body: Record<string, unknown> = {};
    body["audio_id"] = options.audioId;
    if (options.vocalEnd !== undefined) body["vocal_end"] = options.vocalEnd;
    if (options.vocalStart !== undefined) body["vocal_start"] = options.vocalStart;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioId", "callbackUrl", "maxWait", "pollInterval", "vocalEnd", "vocalStart", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/suno/vox", { json: body })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/suno/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** SUNO allows generating higher quality wav files based on the existing audio_id. */
  async wav(options: SunoWavOptions): Promise<TaskHandle> {
    const body: Record<string, unknown> = {};
    body["audio_id"] = options.audioId;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioId", "callbackUrl", "maxWait", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/suno/wav", { json: body })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/suno/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** Suno MIDI API, retrieve MIDI data from generated music. */
  async midi(options: SunoMidiOptions): Promise<TaskHandle> {
    const body: Record<string, unknown> = {};
    body["audio_id"] = options.audioId;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioId", "callbackUrl", "maxWait", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/suno/midi", { json: body })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/suno/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** SUNO allows us to input prompts to generate enhanced song styles. */
  async style(options: SunoStyleOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["prompt"] = options.prompt;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "maxWait", "pollInterval", "prompt", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    return (await this.transport.request('POST', "/suno/style", { json: body })) as Record<string, unknown>;
  }

  /** Suno lyrics generation API. Generates structured song lyrics from a prompt; supports the default and remi-v1 models. */
  async lyrics(options: SunoLyricsOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["model"] = options.model;
    body["prompt"] = options.prompt;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "maxWait", "model", "pollInterval", "prompt", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    return (await this.transport.request('POST', "/suno/lyrics", { json: body })) as Record<string, unknown>;
  }

  /** Suno mashup lyrics API, merge two lyrics into a blended version. */
  async mashup_lyrics(options: SunoMashupLyricsOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["lyrics_a"] = options.lyricsA;
    body["lyrics_b"] = options.lyricsB;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "lyricsA", "lyricsB", "maxWait", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    return (await this.transport.request('POST', "/suno/mashup-lyrics", { json: body })) as Record<string, unknown>;
  }

  /** Suno reference audio upload API, upload audio to get an audio_id for extended generation. */
  async upload(options: SunoUploadOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["audio_url"] = options.audioUrl;
    if (options.personaId !== undefined) body["persona_id"] = options.personaId;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioUrl", "callbackUrl", "maxWait", "personaId", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    return (await this.transport.request('POST', "/suno/upload", { json: body })) as Record<string, unknown>;
  }

  /** Suno Mp3 */
  async mp3(options: SunoMp3Options): Promise<TaskHandle> {
    const body: Record<string, unknown> = {};
    body["audio_id"] = options.audioId;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioId", "callbackUrl", "maxWait", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/suno/mp3", { json: body })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/suno/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** Check Suno audio or persona availability. */
  async availability(options: SunoAvailabilityOptions = {}): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    if (options.audioId !== undefined) body["audio_id"] = options.audioId;
    if (options.personaId !== undefined) body["persona_id"] = options.personaId;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioId", "callbackUrl", "maxWait", "personaId", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    return (await this.transport.request('POST', "/suno/availability", { json: body })) as Record<string, unknown>;
  }

  /** Suno Beta create operation on /suno/custom-models. */
  async createCustomModel(options: SunoCreateCustomModelOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["name"] = options.name;
    body["audio_urls"] = options.audioUrls;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioUrls", "callbackUrl", "idempotencyKey", "maxWait", "name", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "create";
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    return (await this.transport.request('POST', "/suno/custom-models", { json: body, headers: options.idempotencyKey !== undefined ? {"Idempotency-Key": options.idempotencyKey} : {} })) as Record<string, unknown>;
  }

  /** Suno Beta generate operation on /suno/custom-models. */
  async generateWithCustomModel(options: SunoGenerateWithCustomModelOptions): Promise<TaskHandle> {
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    if (options.lyric !== undefined) body["lyric"] = options.lyric;
    if (options.lyricPrompt !== undefined) body["lyric_prompt"] = options.lyricPrompt;
    if (options.style !== undefined) body["style"] = options.style;
    if (options.negativeTags !== undefined) body["negative_tags"] = options.negativeTags;
    if (options.title !== undefined) body["title"] = options.title;
    if (options.instrumental !== undefined) body["instrumental"] = options.instrumental;
    if (options.vocalGender !== undefined) body["vocal_gender"] = options.vocalGender;
    if (options.weirdness !== undefined) body["weirdness"] = options.weirdness;
    if (options.styleInfluence !== undefined) body["style_influence"] = options.styleInfluence;
    if (options.duration !== undefined) body["duration"] = options.duration;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "duration", "id", "instrumental", "lyric", "lyricPrompt", "maxWait", "negativeTags", "pollInterval", "style", "styleInfluence", "title", "vocalGender", "wait", "weirdness"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "generate";
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    if (options.async !== undefined) body.async = options.async;
    const result = (await this.transport.request('POST', "/suno/custom-models", { json: body })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/suno/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** Suno Beta retrieve operation on /suno/custom-models. */
  async getCustomModel(options: SunoGetCustomModelOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "id", "maxWait", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "retrieve";
    return (await this.transport.request('POST', "/suno/custom-models", { json: body })) as Record<string, unknown>;
  }

  /** Suno Beta retrieve_batch operation on /suno/custom-models. */
  async listCustomModels(options: SunoListCustomModelsOptions = {}): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    if (options.limit !== undefined) body["limit"] = options.limit;
    if (options.offset !== undefined) body["offset"] = options.offset;
    if (options.status !== undefined) body["status"] = options.status;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "limit", "maxWait", "offset", "pollInterval", "status", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "retrieve_batch";
    return (await this.transport.request('POST', "/suno/custom-models", { json: body })) as Record<string, unknown>;
  }

  /** Suno Beta delete operation on /suno/custom-models. */
  async archiveCustomModel(options: SunoArchiveCustomModelOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "id", "maxWait", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "delete";
    return (await this.transport.request('POST', "/suno/custom-models", { json: body })) as Record<string, unknown>;
  }

  /** Suno Beta create operation on /suno/projects. */
  async createProject(options: SunoCreateProjectOptions): Promise<Record<string, unknown>> {
    if (typeof options?.idempotencyKey !== 'string' || !options.idempotencyKey.trim()) {
      throw new Error("Idempotency-Key must be supplied for this operation");
    }
    const body: Record<string, unknown> = {};
    body["title"] = options.title;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "idempotencyKey", "maxWait", "pollInterval", "title", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "create";
    return (await this.transport.request('POST', "/suno/projects", { json: body, headers: options.idempotencyKey !== undefined ? {"Idempotency-Key": options.idempotencyKey} : {} })) as Record<string, unknown>;
  }

  /** Suno Beta retrieve operation on /suno/projects. */
  async getProject(options: SunoGetProjectOptions): Promise<Record<string, unknown>> {
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "id", "idempotencyKey", "maxWait", "pollInterval", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "retrieve";
    return (await this.transport.request('POST', "/suno/projects", { json: body, headers: options.idempotencyKey !== undefined ? {"Idempotency-Key": options.idempotencyKey} : {} })) as Record<string, unknown>;
  }

  /** Suno Beta save operation on /suno/projects. */
  async saveProject(options: SunoSaveProjectOptions): Promise<Record<string, unknown>> {
    if (typeof options?.idempotencyKey !== 'string' || !options.idempotencyKey.trim()) {
      throw new Error("Idempotency-Key must be supplied for this operation");
    }
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    body["state"] = options.state;
    if (options.versionId !== undefined) body["version_id"] = options.versionId;
    if (options.title !== undefined) body["title"] = options.title;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "id", "idempotencyKey", "maxWait", "pollInterval", "state", "title", "versionId", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "save";
    return (await this.transport.request('POST', "/suno/projects", { json: body, headers: options.idempotencyKey !== undefined ? {"Idempotency-Key": options.idempotencyKey} : {} })) as Record<string, unknown>;
  }

  /** Suno Beta upload operation on /suno/projects. */
  async uploadProjectAudio(options: SunoUploadProjectAudioOptions): Promise<TaskHandle> {
    if (typeof options?.idempotencyKey !== 'string' || !options.idempotencyKey.trim()) {
      throw new Error("Idempotency-Key must be supplied for this operation");
    }
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    body["version_id"] = options.versionId;
    body["audio_url"] = options.audioUrl;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioUrl", "callbackUrl", "id", "idempotencyKey", "maxWait", "pollInterval", "versionId", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "upload";
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/suno/projects", { json: body, headers: options.idempotencyKey !== undefined ? {"Idempotency-Key": options.idempotencyKey} : {} })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/suno/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** Suno Beta add_track operation on /suno/projects. */
  async addProjectTrack(options: SunoAddProjectTrackOptions): Promise<TaskHandle> {
    if (typeof options?.idempotencyKey !== 'string' || !options.idempotencyKey.trim()) {
      throw new Error("Idempotency-Key must be supplied for this operation");
    }
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    body["version_id"] = options.versionId;
    body["audio_id"] = options.audioId;
    if (options.name !== undefined) body["name"] = options.name;
    if (options.startBeats !== undefined) body["start_beats"] = options.startBeats;
    if (options.endBeats !== undefined) body["end_beats"] = options.endBeats;
    if (options.gain !== undefined) body["gain"] = options.gain;
    if (options.title !== undefined) body["title"] = options.title;
    if (options.color !== undefined) body["color"] = options.color;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "audioId", "callbackUrl", "color", "endBeats", "gain", "id", "idempotencyKey", "maxWait", "name", "pollInterval", "startBeats", "title", "versionId", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "add_track";
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/suno/projects", { json: body, headers: options.idempotencyKey !== undefined ? {"Idempotency-Key": options.idempotencyKey} : {} })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/suno/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** Suno Beta generate_track operation on /suno/projects. */
  async generateProjectTrack(options: SunoGenerateProjectTrackOptions): Promise<TaskHandle> {
    if (typeof options?.idempotencyKey !== 'string' || !options.idempotencyKey.trim()) {
      throw new Error("Idempotency-Key must be supplied for this operation");
    }
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    body["version_id"] = options.versionId;
    body["source_audio_id"] = options.sourceAudioId;
    body["model"] = options.model;
    body["start_seconds"] = options.startSeconds;
    body["end_seconds"] = options.endSeconds;
    body["render_audio_id"] = options.renderAudioId;
    body["stem_control_tags"] = options.stemControlTags;
    if (options.title !== undefined) body["title"] = options.title;
    if (options.tags !== undefined) body["tags"] = options.tags;
    if (options.prompt !== undefined) body["prompt"] = options.prompt;
    if (options.negativeTags !== undefined) body["negative_tags"] = options.negativeTags;
    if (options.instrumental !== undefined) body["instrumental"] = options.instrumental;
    if (options.vocalGender !== undefined) body["vocal_gender"] = options.vocalGender;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "endSeconds", "id", "idempotencyKey", "instrumental", "maxWait", "model", "negativeTags", "pollInterval", "prompt", "renderAudioId", "sourceAudioId", "startSeconds", "stemControlTags", "tags", "title", "versionId", "vocalGender", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "generate_track";
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/suno/projects", { json: body, headers: options.idempotencyKey !== undefined ? {"Idempotency-Key": options.idempotencyKey} : {} })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/suno/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** Suno Beta replace_section operation on /suno/projects. */
  async replaceProjectSection(options: SunoReplaceProjectSectionOptions): Promise<TaskHandle> {
    if (typeof options?.idempotencyKey !== 'string' || !options.idempotencyKey.trim()) {
      throw new Error("Idempotency-Key must be supplied for this operation");
    }
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    body["version_id"] = options.versionId;
    body["source_audio_id"] = options.sourceAudioId;
    body["model"] = options.model;
    body["start_seconds"] = options.startSeconds;
    body["end_seconds"] = options.endSeconds;
    if (options.title !== undefined) body["title"] = options.title;
    if (options.tags !== undefined) body["tags"] = options.tags;
    if (options.prompt !== undefined) body["prompt"] = options.prompt;
    if (options.replacementLyrics !== undefined) body["replacement_lyrics"] = options.replacementLyrics;
    if (options.fixed !== undefined) body["fixed"] = options.fixed;
    if (options.negativeTags !== undefined) body["negative_tags"] = options.negativeTags;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "endSeconds", "fixed", "id", "idempotencyKey", "maxWait", "model", "negativeTags", "pollInterval", "prompt", "replacementLyrics", "sourceAudioId", "startSeconds", "tags", "title", "versionId", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "replace_section";
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/suno/projects", { json: body, headers: options.idempotencyKey !== undefined ? {"Idempotency-Key": options.idempotencyKey} : {} })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/suno/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** Suno Beta commit_candidate operation on /suno/projects. */
  async commitProjectCandidate(options: SunoCommitProjectCandidateOptions): Promise<TaskHandle> {
    if (typeof options?.idempotencyKey !== 'string' || !options.idempotencyKey.trim()) {
      throw new Error("Idempotency-Key must be supplied for this operation");
    }
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    body["version_id"] = options.versionId;
    body["operation_id"] = options.operationId;
    body["candidate_id"] = options.candidateId;
    body["track_id"] = options.trackId;
    if (options.startBeats !== undefined) body["start_beats"] = options.startBeats;
    if (options.endBeats !== undefined) body["end_beats"] = options.endBeats;
    if (options.name !== undefined) body["name"] = options.name;
    if (options.gain !== undefined) body["gain"] = options.gain;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "candidateId", "endBeats", "gain", "id", "idempotencyKey", "maxWait", "name", "operationId", "pollInterval", "startBeats", "trackId", "versionId", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "commit_candidate";
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/suno/projects", { json: body, headers: options.idempotencyKey !== undefined ? {"Idempotency-Key": options.idempotencyKey} : {} })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/suno/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

  /** Suno Beta remove_track operation on /suno/projects. */
  async removeProjectTrack(options: SunoRemoveProjectTrackOptions): Promise<Record<string, unknown>> {
    if (typeof options?.idempotencyKey !== 'string' || !options.idempotencyKey.trim()) {
      throw new Error("Idempotency-Key must be supplied for this operation");
    }
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    body["version_id"] = options.versionId;
    body["track_id"] = options.trackId;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "id", "idempotencyKey", "maxWait", "pollInterval", "trackId", "versionId", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "remove_track";
    return (await this.transport.request('POST', "/suno/projects", { json: body, headers: options.idempotencyKey !== undefined ? {"Idempotency-Key": options.idempotencyKey} : {} })) as Record<string, unknown>;
  }

  /** Suno Beta render operation on /suno/projects. */
  async renderProject(options: SunoRenderProjectOptions): Promise<TaskHandle> {
    if (typeof options?.idempotencyKey !== 'string' || !options.idempotencyKey.trim()) {
      throw new Error("Idempotency-Key must be supplied for this operation");
    }
    const body: Record<string, unknown> = {};
    body["id"] = options.id;
    body["version_id"] = options.versionId;
    body["title"] = options.title;
    if (options.lyrics !== undefined) body["lyrics"] = options.lyrics;
    if (options.tags !== undefined) body["tags"] = options.tags;
    if (options.startBeats !== undefined) body["start_beats"] = options.startBeats;
    if (options.endBeats !== undefined) body["end_beats"] = options.endBeats;
    for (const [key, value] of Object.entries(options)) {
      if (!["async", "callbackUrl", "endBeats", "id", "idempotencyKey", "lyrics", "maxWait", "pollInterval", "startBeats", "tags", "title", "versionId", "wait"].includes(key) && value !== undefined) {
        body[key] = value;
      }
    }
    body.action = "render";
    if (options.callbackUrl !== undefined) body.callback_url = options.callbackUrl;
    body.async = options.async ?? true;
    const result = (await this.transport.request('POST', "/suno/projects", { json: body, headers: options.idempotencyKey !== undefined ? {"Idempotency-Key": options.idempotencyKey} : {} })) as Record<string, unknown>;
    const handle = new TaskHandle(taskId(result), "/suno/tasks", this.transport, result);
    if (options.wait) {
      await handle.wait({ pollInterval: options.pollInterval, maxWait: options.maxWait });
    }
    return handle;
  }

}
