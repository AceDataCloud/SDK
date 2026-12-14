/** AI Chat resources — aichat/conversations endpoint. */

import { Transport } from '../runtime/transport';

export type AiChatModel =
  | 'gpt-6.3-astra'
  | 'gpt-6.2-astra'
  | 'gpt-6.2-sol'
  | 'gpt-6.1-sol'
  | 'mimo-v2.6-pro'
  | 'mimo-v2.6-flash'
  | 'gpt-6.1-terra'
  | 'gpt-6-sol'
  | 'gpt-6-luna'
  | 'grok-4.7'
  | 'gemini-3.8-flash'
  | 'gpt-6-astra'
  | 'gpt-5.6-luna'
  | 'gpt-5.6-terra'
  | 'gpt-5.6-sol-fast'
  | 'gpt-5.6-sol'
  | 'gpt-5.5'
  | 'gpt-5.5-pro'
  | 'gpt-5.4'
  | 'gpt-5.4-mini'
  | 'gpt-5.4-nano'
  | 'gpt-5.4-pro'
  | 'gpt-5.2'
  | 'gpt-5.1'
  | 'gpt-4-all'
  | 'gpt-4.1'
  | 'gpt-4.1-2025-04-14'
  | 'gpt-4.1-mini'
  | 'gpt-4.1-mini-2025-04-14'
  | 'gpt-4o'
  | 'gpt-4o-2024-08-06'
  | 'gpt-4o-2024-11-20'
  | 'gpt-4o-mini'
  | 'gpt-4o-mini-2024-07-18'
  | 'o1-all'
  | 'o1-mini-all'
  | 'o1-preview-all'
  | 'o1-pro-all'
  | 'o3-all'
  | 'o3-mini-2025-01-31-high'
  | 'o3-mini-2025-01-31-low'
  | 'o3-mini-2025-01-31-medium'
  | 'o3-mini-all'
  | 'o3-mini-high'
  | 'o3-mini-high-all'
  | 'o3-mini-low'
  | 'o3-mini-medium'
  | 'o4-mini-all'
  | 'o4-mini-high-all'
  | 'deepseek-v4.1-flash-1017'
  | 'deepseek-v4.1-flash'
  | 'deepseek-v4-flash'
  | 'grok-4.5'
  | 'deepseek-flash'
  | 'deepseek-v4-pro'
  | 'deepseek-v3.2'
  | 'grok-3'
  | 'glm-5.4'
  | 'glm-5.3-flash'
  | 'glm-5.3-flashx'
  | 'glm-5.3'
  | 'glm-5.2'
  | 'glm-5.1'
  | 'glm-5'
  | 'glm-5-turbo'
  | 'glm-4.7'
  | 'glm-4.6'
  | 'glm-4.5'
  | 'glm-4.5v'
  | 'glm-3-turbo'
  | (string & {});

export class AiChat {
  constructor(private transport: Transport) {}

  async create(opts: {
    model?: AiChatModel;
    question?: string;
    id?: string;
    preset?: string;
    stateful?: boolean;
    references?: string[];
    ids?: string[];
    title?: string;
    messages?: Record<string, unknown>[];
    [key: string]: unknown;
  } & (
    | { action?: 'chat'; model: AiChatModel; question: string }
    | { action: 'retrieve' | 'update' | 'delete'; id: string }
    | ({ action: 'retrieve_batch' } & (
      | { ids: string[] }
      | { user_id: string }
      | { application_id: string }
    ))
  )): Promise<Record<string, unknown>> {
    const { model, question, id, preset, stateful, references, ...rest } = opts;
    const body: Record<string, unknown> = { ...rest };
    if (model !== undefined) body.model = model;
    if (question !== undefined) body.question = question;
    if (id !== undefined) body.id = id;
    if (preset !== undefined) body.preset = preset;
    if (stateful !== undefined) body.stateful = stateful;
    if (references !== undefined) body.references = references;
    return this.transport.request('POST', '/aichat/conversations', { json: body });
  }
}
