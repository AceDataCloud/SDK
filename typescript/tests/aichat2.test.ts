import { AceDataCloud, AiChatV2Request } from '../src';

const baseURL = 'https://api.acedata.cloud';
const originalFetch = global.fetch;

afterEach(() => { global.fetch = originalFetch; });

test('preserves the production route and retrieves the original Alpha conversation', async () => {
  const fetchMock = jest.fn()
    .mockResolvedValueOnce(Response.json({ id: 'legacy' }))
    .mockResolvedValueOnce(Response.json({ id: 'original' }))
    .mockResolvedValueOnce(Response.json({ answer: 'fixture' }));
  global.fetch = fetchMock;
  const client = new AceDataCloud({ apiToken: 'fixture-token', baseURL });
  const request: AiChatV2Request = {
    model: 'gpt-4.1',
    message: [{ type: 'text', text: 'fixture' }, { type: 'file_url', file_url: { url: 'https://example.test/a' } }],
    async: true,
    stateful: false,
    allowed_skills: [],
  };
  await expect(client.aichat.create({ model: 'gpt-4.1', question: 'legacy' })).resolves.toEqual({ id: 'legacy' });
  const started = await client.aichat2.create(request);
  await expect(client.aichat2.create({ action: 'retrieve', id: String(started.id) })).resolves.toEqual({ answer: 'fixture' });
  expect(fetchMock.mock.calls.map(([url, opts]) => [url, JSON.parse(opts.body)])).toEqual([
    [baseURL + '/aichat/conversations', { model: 'gpt-4.1', question: 'legacy' }],
    [baseURL + '/aichat2/conversations', request],
    [baseURL + '/aichat2/conversations', { action: 'retrieve', id: 'original' }],
  ]);
});

test('reads structured SSE events without adding a field to the JSON body', async () => {
  const fetchMock = jest.fn().mockResolvedValue(new Response(
    'data: {"type":"text_delta","delta":"fixture"}\n\ndata: {"type":"finished"}\n\ndata: [DONE]\n\n',
    { headers: { 'content-type': 'text/event-stream' } },
  ));
  global.fetch = fetchMock;
  const client = new AceDataCloud({ apiToken: 'fixture-token', baseURL });
  const events = [];
  for await (const event of client.aichat2.createStream({ model: 'gpt-4.1', message: 'fixture' })) events.push(event);
  expect(events).toEqual([{ type: 'text_delta', delta: 'fixture' }, { type: 'finished' }]);
  const [[url, opts]] = fetchMock.mock.calls;
  expect(url).toBe(baseURL + '/aichat2/conversations');
  expect(new Headers(opts.headers).get('accept')).toBe('text/event-stream');
  expect(JSON.parse(opts.body)).toEqual({ model: 'gpt-4.1', message: 'fixture' });
});
