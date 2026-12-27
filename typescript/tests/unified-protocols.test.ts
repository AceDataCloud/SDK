import { AceDataCloud } from '../src/client';

const cases = [
  ['completions', '/v1/chat/completions', 'gemini-4-argon'],
  ['completions', '/v1/chat/completions', 'gpt-4o'],
  ['responses', '/v1/responses', 'gpt-5.4-pro'],
  ...(['completions', 'responses', 'messages'] as const).flatMap(protocol =>
    ['claude-opus-5-6', 'claude-sonnet-5-6', 'gemini-helium', 'deepseek-v4.1-flash-1214', 'MiniMax-M4', 'gemini-3.8-flash', 'gemini-4-argon', 'gemini-4-carbon', 'gemini-4-hydrogen', 'gemini-4-neon', 'gpt-6.3-astra', 'gpt-6.2-astra', 'gpt-6.2-sol', 'glm-5.4', 'glm-5.3-flash', 'glm-5.3-flashx'].map(model =>
      [protocol, protocol === 'completions' ? '/v1/chat/completions' : `/v1/${protocol}`, model] as const)),
  ['completions', '/v1/chat/completions', 'claude-sonnet-5-5'],
  ['messages', '/v1/messages', 'claude-sonnet-5-5'],
  ['messages', '/v1/messages', 'claude-opus-5-5'],
] as const;

describe('Unified protocol entrypoints', () => {
  const originalFetch = global.fetch;
  afterEach(() => { global.fetch = originalFetch; });

  it.each(cases)('%s routes %s for %s without changing its model', async (protocol, path, model) => {
    for (const stream of [false, true]) {
      const data = { model, type: 'fixture' };
      const fetchMock = jest.fn().mockResolvedValue(new Response(
        stream ? `data: ${JSON.stringify(data)}\n\n` : JSON.stringify(data),
        { headers: { 'content-type': stream ? 'text/event-stream' : 'application/json' } },
      ));
      global.fetch = fetchMock;
      const client = new AceDataCloud({ apiToken: 'test-token', baseURL: 'https://api.acedata.cloud', maxRetries: 0 });
      const messages = [{ role: 'user', content: 'Fixture' }];
      const execute = () => {
        if (protocol === 'responses') {
          const options = { model, input: 'Fixture', max_output_tokens: 12 };
          return stream ? client.responses.create({ ...options, stream: true }) : client.responses.create(options);
        }
        if (protocol === 'messages') {
          const options = { model, messages, maxTokens: 12 };
          return stream ? client.chat.messages.create({ ...options, stream: true }) : client.chat.messages.create(options);
        }
        const options = protocol === 'completions' && model === 'MiniMax-M4'
          ? { model, messages, max_completion_tokens: 120, reasoning_effort: 'low' }
          : { model, messages, max_tokens: 12 };
        return stream ? client.chat.completions.create({ ...options, stream: true }) : client.chat.completions.create(options);
      };
      const result = await execute();
      if (stream) {
        const events = [];
        for await (const event of result as AsyncGenerator<Record<string, unknown>>) events.push(event);
        expect(events).toEqual([data]);
      } else expect(result).toEqual(data);
      expect(fetchMock).toHaveBeenCalledTimes(1);
      const [url, options] = fetchMock.mock.calls[0];
      expect(url).toBe(`https://api.acedata.cloud${path}`);
      const headers = new Headers(options.headers);
      expect(headers.get('authorization')).toBe('Bearer test-token');
      expect(headers.has('x-api-key')).toBe(false);
      expect(JSON.parse(options.body)).toEqual({
        model,
        ...(protocol === 'responses' ? { input: 'Fixture', max_output_tokens: 12 }
          : protocol === 'completions' && model === 'MiniMax-M4' ? { messages, max_completion_tokens: 120, reasoning_effort: 'low' }
          : { messages, max_tokens: 12 }),
        ...(stream ? { stream: true } : {}),
      });
    }
  });

  it('keeps existing OpenAI-compatible facade paths', async () => {
    const fetchMock = jest.fn().mockImplementation(() => Promise.resolve(new Response('{}', { headers: { 'content-type': 'application/json' } })));
    global.fetch = fetchMock;
    const client = new AceDataCloud({ apiToken: 'test-token', baseURL: 'https://api.acedata.cloud', maxRetries: 0 });
    await client.openai.chat.completions.create({ model: 'gpt-4.1', messages: [] });
    await client.openai.responses.create({ model: 'gpt-4.1', input: 'Fixture' });
    expect(fetchMock.mock.calls.map(([url]) => url)).toEqual([
      'https://api.acedata.cloud/openai/chat/completions', 'https://api.acedata.cloud/openai/responses',
    ]);
  });
});
