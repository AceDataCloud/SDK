/** Top-level AceDataCloud client for TypeScript. */

import { Transport, TransportOptions } from './runtime/transport';
import type { PaymentHandler } from './runtime/payment';
import { AiChat } from './resources/aichat';
import { AiChatV2 } from './resources/aichat2';
import { Chat } from './resources/chat';
import { Captcha } from './resources/captcha';
import { Images } from './resources/images';
import { Audio } from './resources/audio';
import { Video } from './resources/video';
import { Search } from './resources/search';
import { Tasks } from './resources/tasks';
import { Files } from './resources/files';
import { Platform } from './resources/platform';
import { OpenAI, Responses } from './resources/openai';
import { Gemini } from './resources/gemini';
import { Glm } from './resources/glm';
import { Veo } from './resources/veo';
import { Kling } from './resources/kling';
import { WebExtrator } from './resources/webextrator';
import { Face } from './resources/face';
import { ShortUrl } from './resources/shorturl';
import {
  attachProviders,
  type Digitalhuman,
  type Dreamina,
  type Fish,
  type Flux,
  type Hailuo,
  type Happyhorse,
  type Localization,
  type Luma,
  type Maestro,
  type Minimax,
  type NanoBanana,
  type Producer,
  type QwenImage,
  type Seedance,
  type Seedream,
  type Suno,
  type Wan,
} from './resources/providers';
import type { Tripo } from './resources/providers/tripo';
import type { Acemusic } from './resources/providers/acemusic';

export interface AceDataCloudOptions {
  apiToken?: string;
  baseURL?: string;
  platformBaseURL?: string;
  timeout?: number;
  maxRetries?: number;
  headers?: Record<string, string>;
  /**
   * Optional payment handler invoked when the API returns `402 Payment
   * Required`. Use `createX402PaymentHandler` from
   * `@acedatacloud/x402-client` to enable on-chain payments via X402.
   */
  paymentHandler?: PaymentHandler;
}

export class AceDataCloud {
  readonly aichat: AiChat;
  readonly aichat2: AiChatV2;
  readonly chat: Chat;
  readonly responses: Responses;
  readonly captcha: Captcha;
  readonly images: Images;
  readonly audio: Audio;
  readonly video: Video;
  readonly search: Search;
  readonly tasks: Tasks;
  readonly files: Files;
  readonly platform: Platform;
  readonly openai: OpenAI;
  readonly gemini: Gemini;
  readonly glm: Glm;
  readonly veo: Veo;
  readonly kling: Kling;
  readonly webextrator: WebExtrator;
  readonly face: Face;
  readonly shorturl: ShortUrl;
  declare readonly tripo: Tripo;
  declare readonly acemusic: Acemusic;
  declare readonly happyhorse: Happyhorse;
  declare readonly nanobanana: NanoBanana;
  declare readonly seedance: Seedance;
  declare readonly seedream: Seedream;
  declare readonly suno: Suno;
  declare readonly wan: Wan;
  declare readonly digitalhuman: Digitalhuman;
  declare readonly dreamina: Dreamina;
  declare readonly fish: Fish;
  declare readonly flux: Flux;
  declare readonly hailuo: Hailuo;
  declare readonly localization: Localization;
  declare readonly luma: Luma;
  declare readonly maestro: Maestro;
  declare readonly minimax: Minimax;
  declare readonly producer: Producer;
  declare readonly qwenimage: QwenImage;

  private transport: Transport;

  constructor(opts: AceDataCloudOptions = {}) {
    this.transport = new Transport({
      apiToken: opts.apiToken,
      baseURL: opts.baseURL,
      platformBaseURL: opts.platformBaseURL,
      timeout: opts.timeout,
      maxRetries: opts.maxRetries,
      headers: opts.headers,
      paymentHandler: opts.paymentHandler,
    });

    this.aichat = new AiChat(this.transport);
    this.aichat2 = new AiChatV2(this.transport);
    this.chat = new Chat(this.transport);
    this.responses = new Responses(this.transport, '/v1/responses');
    this.captcha = new Captcha(this.transport);
    this.images = new Images(this.transport);
    this.audio = new Audio(this.transport);
    this.video = new Video(this.transport);
    this.search = new Search(this.transport);
    this.tasks = new Tasks(this.transport);
    this.files = new Files(this.transport);
    this.platform = new Platform(this.transport);
    this.openai = new OpenAI(this.transport);
    this.gemini = new Gemini(this.transport);
    this.glm = new Glm(this.transport);
    this.veo = new Veo(this.transport);
    this.kling = new Kling(this.transport);
    this.webextrator = new WebExtrator(this.transport);
    this.face = new Face(this.transport);
    this.shorturl = new ShortUrl(this.transport);
    // Provider axis: one namespace per service, generated from the specs.
    attachProviders(this as unknown as Record<string, unknown>, this.transport);
  }
}
