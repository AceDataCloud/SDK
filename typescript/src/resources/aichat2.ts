import { Transport } from '../runtime/transport';

const path = '/aichat2/conversations';

export type AiChatV2MessagePart =
  | { type: 'text'; text: string }
  | { type: 'image_url'; image_url: { url: string } }
  | { type: 'file_url'; file_url: { url: string } };

export type AiChatV2ToolResult = { tool_use_id: string; output: string; is_error?: boolean };

export type AiChatV2Request = {
  model?: string;
  question?: string;
  message?: string | AiChatV2MessagePart[];
  stateful?: boolean;
  references?: string[];
  preset?: string;
  max_turns?: number;
  async?: boolean;
  callback_url?: string;
  allowed_skills?: string[];
  allowed_mcp_servers?: string[];
  unattended_policy?: Record<string, unknown>;
  tool_results?: AiChatV2ToolResult[];
  messages?: Record<string, unknown>[];
  title?: string;
  user_id?: string;
  application_id?: string;
  model_group?: 'chatgpt' | 'claude' | 'gemini' | 'grok' | 'kimi' | 'glm' | 'deepseek' | 'mimo';
  offset?: number;
  limit?: number;
} & (
  | { action?: 'chat'; model: string; id?: string }
  | { action: 'retrieve_batch' }
  | { action: 'retrieve' | 'update' | 'delete' | 'share' | 'unshare'; id: string }
);

/** Alpha AI Chat conversation operations. */
export class AiChatV2 {
  constructor(private transport: Transport) {}

  /** Send a JSON action. Use retrieve with the returned ID after async chat. */
  create(options: AiChatV2Request): Promise<Record<string, unknown>> {
    return this.transport.request('POST', path, { json: options });
  }

  /** Yield the structured events from an SSE conversation. */
  async *createStream(options: AiChatV2Request): AsyncGenerator<Record<string, unknown>> {
    for await (const chunk of this.transport.requestStream('POST', path, { json: options })) {
      yield JSON.parse(chunk);
    }
  }
}
