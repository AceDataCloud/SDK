/** @acedatacloud/sdk — Official TypeScript SDK for AceDataCloud. */

export { AceDataCloud, AceDataCloudOptions } from './client';

export {
  AceDataCloudError,
  APIError,
  AuthenticationError,
  InsufficientBalanceError,
  ModerationError,
  RateLimitError,
  ResourceDisabledError,
  TimeoutError,
  TokenMismatchError,
  TransportError,
  ValidationError,
} from './runtime/errors';

export type { CredentialPage, CredentialSummary } from './resources/platform';
export { TaskHandle, TaskHandleOptions } from './runtime/tasks';
export { Magi } from './resources/providers/magi';
export type { MagiGenerateOptions, MagiTasksOptions } from './resources/providers/magi';
export { Acemusic } from './resources/providers/acemusic';
export type { AcemusicAsset, AcemusicAssetResult, AcemusicAssetList } from './resources/acemusic-assets';
export type {
  AcemusicGenerateOptions,
  AcemusicGetAssetOptions,
  AcemusicListAssetsOptions,
  AcemusicUploadAssetOptions,
  AcemusicLyricsOptions,
  AcemusicTasksOptions,
} from './resources/providers/acemusic';

export type {
  PaymentHandler,
  PaymentHandlerContext,
  PaymentHandlerResult,
  PaymentRequirement,
  PaymentRequiredBody,
} from './runtime/payment';

export type { AiChatModel } from './resources/aichat';
export type { AiChatV2MessagePart, AiChatV2Request, AiChatV2ToolResult } from './resources/aichat2';
export type { GeminiGenerateContentRequest } from './resources/gemini';
export type { GlmModel } from './resources/glm';
export type { ImageProvider } from './resources/images';
export type { VideoProvider } from './resources/video';
export type { VeoModel } from './resources/veo';
export type {
  KlingCameraControl,
  KlingGenerateOptions,
  KlingModel,
  KlingReferenceImage,
  KlingReferenceVideo,
} from './resources/kling';
export type { AudioProvider } from './resources/audio';
