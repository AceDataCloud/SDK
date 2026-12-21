import { AceDataCloud, GeminiGenerateContentRequest } from '../src';

const baseURL = 'https://api.acedata.cloud';
const originalFetch = global.fetch;

afterEach(() => { global.fetch = originalFetch; });

test.each([
  { duration: 3, resolution: '360p' },
  { duration: 15, resolution: '4K', generation_type: 'reference', image_urls: ['https://example.test/frame.png'] },
  { generation_type: 'edit', video_urls: ['https://example.test/input.mp4'] },
  { duration: 10, generation_type: 'extend', video_urls: ['https://example.test/input.mp4'] },
])('preserves Omni video fields and queries the original task: %j', async fields => {
  const { TaskHandle } = await import('../src/runtime/tasks');
  const pending = { id: 'omni-task', response: { data: [{ state: 'pending', video_url: null }] } };
  const completed = { id: 'omni-task', response: { success: true, data: [{ state: 'succeeded', video_url: 'https://example.test/out.mp4' }] } };
  const fetchMock = jest.fn()
    .mockResolvedValueOnce(Response.json({ task_id: 'omni-task' }))
    .mockResolvedValueOnce(Response.json(pending))
    .mockResolvedValueOnce(Response.json(completed));
  global.fetch = fetchMock;
  const client = new AceDataCloud({ apiToken: 'fixture-token', baseURL, maxRetries: 0 });
  const handle = await client.video.generate({ provider: 'gemini', model: 'omni-1.2-flash', prompt: 'Fixture', async: true, ...fields });
  expect(handle).toBeInstanceOf(TaskHandle);
  const task = handle as InstanceType<typeof TaskHandle>;
  expect(await task.get()).toEqual(pending);
  expect(await task.get()).toEqual(completed);
  expect(task.urls()).toEqual(['https://example.test/out.mp4']);
  expect(fetchMock.mock.calls.map(([url, opts]) => [url, opts.method, JSON.parse(opts.body)])).toEqual([
    [baseURL + '/gemini/videos', 'POST', { model: 'omni-1.2-flash', prompt: 'Fixture', async: true, ...fields }],
    [baseURL + '/gemini/tasks', 'POST', { action: 'retrieve', id: 'omni-task' }],
    [baseURL + '/gemini/tasks', 'POST', { action: 'retrieve', id: 'omni-task' }],
  ]);
});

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

test.each([
  ['gemini-3.1-flash-lite-image', '1024px'],
  ['gemini-nano-banana-2.1', '4K'],
  ['gemini-nano-banana-3', '8K'],
])('preserves native image model %s and size %s', async (model, imageSize) => {
  const body = {
    contents: [{ role: 'user', parts: [
      { text: 'Make the mug blue.' },
      { inlineData: { mimeType: 'image/png', data: 'aW5wdXQ=' } },
    ] }],
    generationConfig: { responseModalities: ['IMAGE'], imageConfig: { imageSize } },
  };
  const image = { inlineData: { mimeType: 'image/png', data: 'b3V0cHV0' }, thoughtSignature: 'Zml4dHVyZQ==' };
  const expected = { candidates: [{ content: { role: 'model', parts: [image] } }] };
  const fetchMock = jest.fn().mockResolvedValueOnce(Response.json(expected));
  global.fetch = fetchMock;
  const client = new AceDataCloud({ apiToken: 'fixture-token', baseURL, maxRetries: 0 });

  expect(await client.gemini.generateContent({ model, ...body })).toEqual(expected);
  expect(fetchMock).toHaveBeenCalledTimes(1);
  const [url, opts] = fetchMock.mock.calls[0];
  expect(url).toBe(`${baseURL}/v1/models/${model}:generateContent`);
  expect(opts.method).toBe('POST');
  expect(JSON.parse(opts.body)).toEqual(body);
});
