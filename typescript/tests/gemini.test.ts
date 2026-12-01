import { AceDataCloud, GeminiGenerateContentRequest } from '../src';

const baseURL = 'https://api.acedata.cloud';
const originalFetch = global.fetch;

afterEach(() => { global.fetch = originalFetch; });

test('preserves the native Gemini JSON body and reads its SSE objects', async () => {
  const { model, ...body }: GeminiGenerateContentRequest = {
    model: 'gemini-4-argon',
    contents: [{ role: 'user', parts: [
      { text: 'Describe this image.' },
      { fileData: { mimeType: 'image/png', fileUri: 'https://example.test/image.png' } },
    ] }],
    systemInstruction: { parts: [{ text: 'Keep it brief.' }] },
    generationConfig: { temperature: 0, thinkingConfig: { includeThoughts: false } },
    safetySettings: [],
    tools: [{ functionDeclarations: [{ name: 'fixture_tool' }] }],
    toolConfig: { functionCallingConfig: { mode: 'AUTO' } },
  };
  const result = { candidates: [{ content: { role: 'model', parts: [{ text: 'A paper boat.' }] }, finishReason: 'STOP' }] };
  const usage = { candidates: null, usageMetadata: { promptTokenCount: 12, candidatesTokenCount: 4 } };
  const fetchMock = jest.fn()
    .mockResolvedValueOnce(Response.json(result))
    .mockResolvedValueOnce(new Response(
      `: keep-alive\n\ndata: ${JSON.stringify(result)}\n\ndata: ${JSON.stringify(usage)}\n\n`,
      { headers: { 'content-type': 'text/event-stream' } },
    ));
  global.fetch = fetchMock;
  const client = new AceDataCloud({ apiToken: 'fixture-token', baseURL, maxRetries: 0 });
  expect(await client.gemini.generateContent({ model, ...body })).toEqual(result);
  const frames = [];
  for await (const frame of client.gemini.streamGenerateContent({ model, ...body })) frames.push(frame);
  expect(frames).toEqual([result, usage]);

  expect(fetchMock.mock.calls.map(([url, opts]) => [url, opts.method, JSON.parse(opts.body)])).toEqual([
    [baseURL + '/v1/models/gemini-4-argon:generateContent', 'POST', body],
    [baseURL + '/v1/models/gemini-4-argon:streamGenerateContent?alt=sse', 'POST', body],
  ]);
  for (const [, opts] of fetchMock.mock.calls) {
    expect(new Headers(opts.headers).get('authorization')).toBe('Bearer fixture-token');
    expect(new Headers(opts.headers).has('x-goog-api-key')).toBe(false);
  }
  expect(new Headers(fetchMock.mock.calls[1][1].headers).get('accept')).toBe('text/event-stream');
});
