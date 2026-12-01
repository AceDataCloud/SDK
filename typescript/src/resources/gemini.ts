import { Transport } from '../runtime/transport';

/** Native Gemini fields. The model identifies the URL path. */
export interface GeminiGenerateContentRequest {
  model: string;
  contents: Record<string, unknown>[];
  generationConfig?: Record<string, unknown>;
  systemInstruction?: Record<string, unknown>;
  safetySettings?: Record<string, unknown>[];
  tools?: Record<string, unknown>[];
  toolConfig?: Record<string, unknown>;
  [key: string]: unknown;
}

/** Gemini native GenerateContent resources. */
export class Gemini {
  constructor(private transport: Transport) {}

  /** Send a native JSON request and return the Gemini response object. */
  generateContent({ model, ...body }: GeminiGenerateContentRequest): Promise<Record<string, unknown>> {
    const path = `/v1/models/${encodeURIComponent(model)}:generateContent`;
    return this.transport.request('POST', path, { json: body });
  }

  /** Yield the native JSON response objects from the Gemini SSE stream. */
  async *streamGenerateContent({ model, ...body }: GeminiGenerateContentRequest): AsyncGenerator<Record<string, unknown>> {
    const path = `/v1/models/${encodeURIComponent(model)}:streamGenerateContent?alt=sse`;
    for await (const chunk of this.transport.requestStream('POST', path, { json: body })) {
      yield JSON.parse(chunk);
    }
  }
}
