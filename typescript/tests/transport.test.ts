import { AceDataCloud } from '../src/client';
import { Transport } from '../src/runtime/transport';
import { TimeoutError } from '../src/runtime/errors';

describe('Suno retry permission', () => {
  afterEach(() => { jest.restoreAllMocks(); jest.useRealTimers(); });

  it.each([undefined, false, true, 'true', 1])('requires literal true, not %p', async (retryable) => {
    jest.useFakeTimers();
    const body = { error: { code: 'api_error', message: 'Fixture', ...(retryable === undefined ? {} : { retryable }) } };
    const fetchMock = jest.spyOn(global, 'fetch').mockImplementation(async () =>
      new Response(JSON.stringify(body), { status: 503 }));
    const transport = new Transport({ apiToken: 'test-token', maxRetries: 2 });
    const result = expect(transport.request('POST', '/suno/audios', { json: { prompt: 'A song' } }))
      .rejects.toMatchObject({ body });
    await jest.runAllTimersAsync();
    await result;
    expect(fetchMock).toHaveBeenCalledTimes(retryable === true ? 3 : 1);
    expect(new Set(fetchMock.mock.calls.map(([, opts]) => opts!.body)).size).toBe(1);
  });

  it.each([new Error('Connection lost'), Object.assign(new Error('Timeout'), { name: 'AbortError' })])(
    'does not retry network failures (%s)', async (error) => {
      const fetchMock = jest.spyOn(global, 'fetch').mockRejectedValue(error);
      const transport = new Transport({ apiToken: 'test-token' });
      await expect(transport.request('POST', '/suno/audios', { json: { prompt: 'A song' } })).rejects.toThrow();
      expect(fetchMock).toHaveBeenCalledTimes(1);
    });
});

describe('Google SERP link resolution', () => {
  afterEach(() => { jest.restoreAllMocks(); });

  it.each([undefined, false, true])('preserves resolveLinks=%p on the wire', async (resolveLinks) => {
    const response = { organic: [{ title: 'Fixture', link: 'https://example.com' }] };
    const fetchMock = jest.spyOn(global, 'fetch').mockResolvedValue(
      new Response(JSON.stringify(response), { headers: { 'content-type': 'application/json' } })
    );
    const client = new AceDataCloud({ apiToken: 'test-token', maxRetries: 0 });
    const result = await client.search.google({
      query: 'example', country: 'US', page: 2, number: 10,
      ...(resolveLinks === undefined ? {} : { resolveLinks }),
    });
    expect(result).toEqual(response);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(fetchMock.mock.calls[0][0]).toBe('https://x402.acedata.cloud/serp/google');
    const request = fetchMock.mock.calls[0][1]!;
    expect(request.method).toBe('POST');
    expect(JSON.parse(request.body as string)).toEqual({
      query: 'example', type: 'search', country: 'US', page: 2, number: 10,
      ...(resolveLinks === undefined ? {} : { resolve_links: resolveLinks }),
    });
  });

  it.each([false, true])('preserves the existing snake-case extra parameter (%p)', async (resolve_links) => {
    const fetchMock = jest.spyOn(global, 'fetch').mockResolvedValue(
      new Response('{"organic":[]}', { headers: { 'content-type': 'application/json' } })
    );
    const client = new AceDataCloud({ apiToken: 'test-token', maxRetries: 0 });
    await client.search.google({ query: 'example', resolve_links });
    expect(JSON.parse(fetchMock.mock.calls[0][1]!.body as string)).toEqual({
      query: 'example', type: 'search', resolve_links,
    });
  });
});

describe('Transport API base URL', () => {
  afterEach(() => {
    jest.restoreAllMocks();
  });

  it('uses the dedicated X402 host by default', async () => {
    const fetchMock = jest.spyOn(global, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({ ok: true }), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })
    );
    const transport = new Transport({ apiToken: 'test-token', maxRetries: 0 });

    await transport.request('POST', '/openai/chat/completions', { json: { model: 'test' } });

    expect(fetchMock).toHaveBeenCalledWith(
      'https://x402.acedata.cloud/openai/chat/completions',
      expect.any(Object)
    );
  });

  it.each(['create', 'stream', 'countTokens'] as const)(
    'preserves native Messages configuration and beta headers for %s',
    async (operation) => {
      const fetchMock = jest.spyOn(global, 'fetch').mockResolvedValue(
        operation === 'stream'
          ? new Response('', { status: 200, headers: { 'content-type': 'text/event-stream' } })
          : new Response('{}', { status: 200, headers: { 'content-type': 'application/json' } })
      );
      const client = new AceDataCloud({
        apiToken: 'test-token',
        maxRetries: 0,
        headers: { 'anthropic-beta': 'thinking-display-updates-2026-08-18' },
      });
      const opts = {
        model: 'claude-sonnet-5-5',
        messages: [],
        thinking: { type: 'between_tools', display: 'updates', extension: { enabled: true } },
        ...(operation === 'countTokens'
          ? {}
          : {
              metadata: { user_id: 'example-user-001' },
              output_config: { effort: 'future-effort', extension: true },
              temperature: 0.7,
            }),
      };

      if (operation === 'countTokens') {
        await client.chat.messages.countTokens(opts);
      } else if (operation === 'stream') {
        const chunks = [];
        for await (const chunk of await client.chat.messages.create({ ...opts, stream: true })) {
          chunks.push(chunk);
        }
        expect(chunks).toEqual([]);
      } else {
        await client.chat.messages.create(opts);
      }

      const path = operation === 'countTokens' ? '/v1/messages/count_tokens' : '/v1/messages';
      expect(fetchMock).toHaveBeenCalledTimes(1);
      expect(fetchMock.mock.calls[0][0]).toBe(`https://x402.acedata.cloud${path}`);
      const request = fetchMock.mock.calls[0][1]!;
      expect(request.method).toBe('POST');
      expect(request.headers).toMatchObject({
        'anthropic-beta': 'thinking-display-updates-2026-08-18',
      });
      expect(JSON.parse(request.body as string)).toEqual({
        ...opts,
        ...(operation === 'countTokens' ? {} : { max_tokens: 4096 }),
        ...(operation === 'stream' ? { stream: true } : {}),
      });
    }
  );

  it.each(['completions', 'responses', 'messages'] as const)(
    'preserves reported cache usage and cost for %s without recalculation',
    async (operation) => {
      const usage = {
        ...(operation === 'completions'
          ? { prompt_tokens: 100, completion_tokens: 5, prompt_tokens_details: { cached_tokens: 40 } }
          : operation === 'responses'
            ? { input_tokens: 100, output_tokens: 5, input_tokens_details: { cached_tokens: 40 } }
            : { input_tokens: 60, output_tokens: 5, cache_read_input_tokens: 40, cache_creation_input_tokens: 10 }),
        cost: { amount: 0.0123, currency: 'Credits', list_amount: 0.0246 },
      };
      const client = new AceDataCloud({ apiToken: 'test-token', maxRetries: 0 });
      const fetchMock = jest.spyOn(global, 'fetch');
      for (const stream of [false, true] as const) {
        const payload = stream && operation === 'responses'
          ? { type: 'response.completed', response: { usage } }
          : stream && operation === 'messages'
            ? { type: 'message_delta', usage }
            : { usage };
        fetchMock.mockResolvedValueOnce(new Response(
          stream ? `data: ${JSON.stringify(payload)}\n\n` : JSON.stringify(payload),
          { status: 200, headers: { 'content-type': stream ? 'text/event-stream' : 'application/json' } },
        ));
        let result;
        if (operation === 'responses') {
          result = stream
            ? await client.openai.responses.create({ model: 'gpt-5.6-sol-fast', input: 'Hello', stream: true })
            : await client.openai.responses.create({ model: 'gpt-5.6-sol-fast', input: 'Hello' });
        } else {
          const resource = operation === 'completions' ? client.openai.chat.completions : client.chat.messages;
          result = stream
            ? await resource.create({ model: 'gpt-5.6-sol-fast', messages: [], stream: true })
            : await resource.create({ model: 'gpt-5.6-sol-fast', messages: [] });
        }
        if (stream) {
          const chunks = [];
          for await (const chunk of result as AsyncGenerator<Record<string, unknown>>) chunks.push(chunk);
          expect(chunks).toEqual([payload]);
        } else {
          expect(result).toEqual(payload);
        }
      }
      expect(fetchMock).toHaveBeenCalledTimes(2);
    },
  );

  it.each([false, true])('preserves application overdraft state %s and negative balances', async (allowOverdraft) => {
    const application = { allow_overdraft: allowOverdraft, remaining_amount: -1, used_amount: 2, type: 'Usage' };
    const fetchMock = jest.spyOn(global, 'fetch');
    for (const payload of [application, { results: [application] }, application]) {
      fetchMock.mockResolvedValueOnce(new Response(JSON.stringify(payload), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      }));
    }
    const client = new AceDataCloud({ apiToken: 'test-token', maxRetries: 0 });

    expect(await client.platform.applications.get('app-1')).toEqual(application);
    expect(await client.platform.applications.list()).toEqual({ results: [application] });
    expect(await client.platform.applications.create({ serviceId: 'svc-1' })).toEqual(application);
    expect(fetchMock.mock.calls.map(([url, opts]) => [url, opts!.method])).toEqual([
      ['https://platform.acedata.cloud/api/v1/applications/app-1/', 'GET'],
      ['https://platform.acedata.cloud/api/v1/applications/', 'GET'],
      ['https://platform.acedata.cloud/api/v1/applications/', 'POST'],
    ]);
    expect(JSON.parse(fetchMock.mock.calls[2][1]!.body as string)).toEqual({ service_id: 'svc-1' });
  });

  it('preserves exclusive packages on application detail', async () => {
    const detail = { id: 'app-1', exclusive_packages: [{ id: 'offer-1', amount: 100, price: 8, final_price: 8 }] };
    const fetchMock = jest.spyOn(global, 'fetch').mockResolvedValueOnce(Response.json(detail));
    const client = new AceDataCloud({ apiToken: 'fixture-account-token' });

    expect(await client.platform.applications.get('app-1')).toEqual(detail);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(fetchMock.mock.calls[0][0]).toBe('https://platform.acedata.cloud/api/v1/applications/app-1/');
  });

  it.each([undefined, null, [], ['192.0.2.0/24', '2001:db8::1']].map(value => [value]))(
    'preserves credential IP restrictions %p', async (allowed_ips) => {
      const payload = { id: 'cred-1', allowed_ips: allowed_ips?.length ? allowed_ips : null };
      const fetchMock = jest.spyOn(global, 'fetch').mockResolvedValueOnce(Response.json(payload, { status: 201 }));
      const client = new AceDataCloud({ apiToken: 'fixture-account-token', maxRetries: 0 });

      expect(await client.platform.credentials.create({ applicationId: 'app-1', allowed_ips })).toEqual(payload);
      expect(fetchMock).toHaveBeenCalledTimes(1);
      const [url, options] = fetchMock.mock.calls[0];
      expect(url).toBe('https://platform.acedata.cloud/api/v1/credentials/');
      expect(options?.method).toBe('POST');
      expect(JSON.parse(options?.body as string)).toEqual({
        application_id: 'app-1', ...(allowed_ips === undefined ? {} : { allowed_ips }),
      });
    },
  );

  it.each(['items', 'results'])('projects mixed credential %s without secrets', async collection => {
    const payload = { count: 7, [collection]: [
      { id: 'legacy', token: 'private', token_part: 'private', application: { credentials: [{ password: 'private' }] } },
      { id: 'new', token_once: true, token_part: 'ab****cd', token: null },
    ] };
    const fetchMock = jest.spyOn(global, 'fetch').mockResolvedValueOnce(Response.json(payload));
    const { credentials } = new AceDataCloud({ apiToken: 'fixture' }).platform;
    expect(await credentials.listMetadata({ application_id: 'app', offset: '5' })).toEqual({
      count: 7, items: [
        { id: 'legacy', token_once: false, token_part: null },
        { id: 'new', token_once: true, token_part: 'ab****cd' },
      ],
    });
    const url = new URL(String(fetchMock.mock.calls[0][0]));
    expect(Object.fromEntries(url.searchParams)).toEqual({
      application_id: 'app', offset: '5', credential_metadata_only: '1',
    });
  });

  it.each(['create', 'rotate'])('disables duplicate one-time %s with explicit retry off', async operation => {
    const issued = { id: 'cred', token_once: true, token: 'private' };
    const fetchMock = jest.spyOn(global, 'fetch')
      .mockResolvedValueOnce(Response.json(issued))
      .mockImplementation(async () => Response.json({ detail: 'Fixture' }, { status: 503 }));
    const { credentials } = new AceDataCloud({ apiToken: 'fixture', maxRetries: 1 }).platform;
    const send = () => operation === 'create'
      ? credentials.create({ applicationId: 'app', retry: false })
      : credentials.rotate('cred', { retry: false });
    expect(await send()).toEqual(issued);
    await expect(send()).rejects.toMatchObject({ statusCode: 503 });
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(String(fetchMock.mock.calls[0][1]?.body)).not.toContain('retry');
  });

  it('issues scoped account tokens and checks their effective permissions on the management host', async () => {
    const base = 'https://platform.acedata.cloud/api/v1/platform-tokens';
    const scopes = ['usage:read'];
    const grants = { scopes: ['orders:read', ...scopes] };
    const issued = { id: 'token-id', token: 'fixture-token', scopes };
    const subject = { id: 'user-id', permissions: scopes };
    const fetchMock = jest.spyOn(global, 'fetch')
      .mockResolvedValueOnce(Response.json(grants))
      .mockResolvedValueOnce(Response.json(issued, { status: 201 }))
      .mockResolvedValueOnce(Response.json(subject));
    const { accountTokens } = new AceDataCloud({ apiToken: 'test-token' }).platform;

    expect(await accountTokens.grantableScopes()).toEqual(grants);
    expect(await accountTokens.createScoped(scopes)).toEqual(issued);
    const scoped = new AceDataCloud({ apiToken: issued.token });
    expect(await scoped.platform.accountTokens.me()).toEqual(subject);
    expect(fetchMock.mock.calls.map(([url, opts]) => [url, opts?.method])).toEqual([
      [`${base}/scoped/`, 'GET'], [`${base}/scoped/`, 'POST'], [`${base}/me/`, 'GET'],
    ]);
    expect(fetchMock.mock.calls[1][1]?.headers).toMatchObject({ authorization: 'Bearer test-token' });
    expect(JSON.parse(fetchMock.mock.calls[1][1]?.body as string)).toEqual({ scopes });
    expect(fetchMock.mock.calls[2][1]?.headers).toMatchObject({ authorization: 'Bearer fixture-token' });
  });

  it.each([403, 503])('does not retry scoped account token creation after HTTP %s', async (status) => {
    const fetchMock = jest.spyOn(global, 'fetch').mockImplementation(async () =>
      Response.json({ detail: 'Fixture' }, { status }));
    const { accountTokens } = new AceDataCloud({ apiToken: 'test-token', maxRetries: 1 }).platform;

    await expect(accountTokens.createScoped(['usage:read'])).rejects.toMatchObject({ statusCode: status });
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(fetchMock.mock.calls[0][0]).toBe('https://platform.acedata.cloud/api/v1/platform-tokens/scoped/');
  });

  it('fetches compact document navigation with pagination and repeated IDs', async () => {
    const ids = ['00549e5b-5743-4561-89ae-0bce8ad3173b', 'e50aac04-d8d2-427e-a350-e2af655199a5'];
    const page = { count: 2, items: [{ id: ids[1], parent_id: ids[0] }] };
    const fetchMock = jest.spyOn(global, 'fetch').mockResolvedValueOnce(new Response(JSON.stringify(page)));
    const client = new AceDataCloud({ apiToken: 'test-token', maxRetries: 0 });
    const params = new URLSearchParams({ limit: '1', offset: '1', tag: 'development', lang: 'en' });
    for (const id of ids) params.append('id', id);

    expect(await client.platform.documents.navigation(params)).toEqual(page);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, options] = fetchMock.mock.calls[0];
    const request = new URL(String(url));
    expect(`${request.origin}${request.pathname}`).toBe('https://platform.acedata.cloud/api/v1/documents/');
    expect(options?.method).toBe('GET');
    expect(request.searchParams.getAll('id')).toEqual(ids);
    expect(Object.fromEntries(request.searchParams)).toEqual({
      limit: '1', offset: '1', tag: 'development', lang: 'en', id: ids[1], view: 'navigation',
    });
    expect(params.has('view')).toBe(false);
  });

  it.each(['us', 'cn', null])('preserves the IP-detected config region %s', async (region) => {
    const config = { features: {}, region };
    const fetchMock = jest.spyOn(global, 'fetch').mockResolvedValue(
      new Response(JSON.stringify(config), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })
    );
    const client = new AceDataCloud({ apiToken: 'test-token', maxRetries: 0 });

    expect(await client.platform.config.get()).toEqual(config);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(fetchMock.mock.calls[0][0]).toBe('https://platform.acedata.cloud/api/v1/config/');
    expect(fetchMock.mock.calls[0][1]!.method).toBe('GET');
  });

  it('preserves an explicit API base URL override', async () => {
    const fetchMock = jest.spyOn(global, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({ ok: true }), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      })
    );
    const transport = new Transport({
      apiToken: 'test-token',
      baseURL: 'https://api.acedata.cloud/',
      maxRetries: 0,
    });

    await transport.request('GET', '/openai/models');

    expect(fetchMock).toHaveBeenCalledWith('https://api.acedata.cloud/openai/models', expect.any(Object));
  });

  it('maps aborted requests to the SDK TimeoutError', async () => {
    jest.spyOn(global, 'fetch').mockRejectedValue(new DOMException('aborted', 'AbortError'));
    const transport = new Transport({ apiToken: 'test-token', maxRetries: 0 });

    await expect(transport.request('GET', '/openai/models')).rejects.toBeInstanceOf(TimeoutError);
  });

  it('retries once with payment headers when maxRetries is zero', async () => {
    const paymentHandler = jest.fn().mockResolvedValue({
      headers: { 'X-Payment': 'signed-payment' },
    });
    const fetchMock = jest
      .spyOn(global, 'fetch')
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ accepts: [{ network: 'base', scheme: 'exact' }] }), { status: 402 })
      )
      .mockResolvedValueOnce(new Response(JSON.stringify({ ok: true }), { status: 200 }));
    const transport = new Transport({ paymentHandler, maxRetries: 0 });

    await transport.request('POST', '/openai/chat/completions', { json: { model: 'test' } });

    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(fetchMock.mock.calls[1][1]?.headers).toMatchObject({ 'X-Payment': 'signed-payment' });
  });

  it.each(['eip155:8453', 'eip155:42161'])(
    'forwards PAYMENT-REQUIRED for %s when the 402 body has no accepts list', async (network) => {
      const paymentHandler = jest.fn().mockResolvedValue({
        headers: { 'PAYMENT-SIGNATURE': 'signed-payment' },
      });
      const required = {
        x402Version: 2,
        accepts: [{ network, scheme: 'exact', amount: '1' }],
      };
      const fetchMock = jest
        .spyOn(global, 'fetch')
        .mockResolvedValueOnce(
          new Response(JSON.stringify({ error: 'payment required' }), {
            status: 402,
            headers: { 'PAYMENT-REQUIRED': btoa(JSON.stringify(required)) },
          })
        )
        .mockResolvedValueOnce(new Response(JSON.stringify({ ok: true }), { status: 200 }));

      const transport = new Transport({ paymentHandler, maxRetries: 0 });
      await transport.request('GET', '/paid');

      expect(paymentHandler).toHaveBeenCalledWith(
        expect.objectContaining({ accepts: required.accepts })
      );
      expect(fetchMock.mock.calls[1][1]?.headers).toMatchObject({
        'PAYMENT-SIGNATURE': 'signed-payment',
      });
    }
  );

  it('does not retry a paid request with the same signature', async () => {
    const paymentHandler = jest.fn().mockResolvedValue({
      headers: { 'X-Payment': 'signed-payment' },
    });
    const fetchMock = jest
      .spyOn(global, 'fetch')
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ accepts: [{ network: 'base', scheme: 'exact' }] }), { status: 402 })
      )
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ error: { message: 'upstream failed' } }), { status: 500 })
      )
      .mockResolvedValueOnce(new Response(JSON.stringify({ ok: true }), { status: 200 }));
    const transport = new Transport({ paymentHandler, maxRetries: 2 });

    await expect(
      transport.request('POST', '/openai/chat/completions', { json: { model: 'test' } })
    ).rejects.toThrow('upstream failed');

    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it.each([null, [], 'error', { accepts: 'base' }, { accepts: [null] }])(
    'rejects malformed payment requirements: %p',
    async (body) => {
      const paymentHandler = jest.fn();
      jest.spyOn(global, 'fetch').mockResolvedValue(
        new Response(JSON.stringify(body), { status: 402 })
      );
      const transport = new Transport({ paymentHandler, maxRetries: 0 });

      await expect(
        transport.request('POST', '/openai/chat/completions', { json: { model: 'test' } })
      ).rejects.toMatchObject({ code: 'invalid_402' });

      expect(paymentHandler).not.toHaveBeenCalled();
    }
  );

  it('retries streaming requests with payment headers', async () => {
    const paymentHandler = jest.fn().mockResolvedValue({
      headers: { 'X-Payment': 'signed-payment' },
    });
    const fetchMock = jest
      .spyOn(global, 'fetch')
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ accepts: [{ network: 'base', scheme: 'exact' }] }), { status: 402 })
      )
      .mockResolvedValueOnce(
        new Response('data: {"delta":"ok"}\n\ndata: [DONE]\n\n', {
          status: 200,
          headers: { 'content-type': 'text/event-stream' },
        })
      );
    const transport = new Transport({ paymentHandler, maxRetries: 0 });

    const chunks: string[] = [];
    for await (const chunk of transport.requestStream('POST', '/openai/chat/completions', {
      json: { model: 'test', stream: true },
    })) {
      chunks.push(chunk);
    }

    expect(chunks).toEqual(['{"delta":"ok"}']);
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(fetchMock.mock.calls[1][1]?.headers).toMatchObject({ 'X-Payment': 'signed-payment' });
    expect(fetchMock.mock.calls[1][1]?.signal).not.toBe(fetchMock.mock.calls[0][1]?.signal);
  });

  it('cancels a paid stream when the consumer exits early', async () => {
    const paymentHandler = jest.fn().mockResolvedValue({
      headers: { 'X-Payment': 'signed-payment' },
    });
    const cancel = jest.fn();
    const streamBody = new ReadableStream<Uint8Array>({
      start(controller) {
        controller.enqueue(new TextEncoder().encode('data: {"delta":"ok"}\n\n'));
      },
      cancel,
    });
    jest
      .spyOn(global, 'fetch')
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ accepts: [{ network: 'base', scheme: 'exact' }] }), { status: 402 })
      )
      .mockResolvedValueOnce(new Response(streamBody, { status: 200 }));
    const transport = new Transport({ paymentHandler, maxRetries: 0 });

    for await (const _chunk of transport.requestStream('POST', '/openai/chat/completions', {
      json: { model: 'test', stream: true },
    })) {
      break;
    }

    expect(cancel).toHaveBeenCalledTimes(1);
  });

  it('resets the idle timeout after each stream chunk', async () => {
    const encoder = new TextEncoder();
    const streamBody = new ReadableStream<Uint8Array>({
      async start(controller) {
        await new Promise((resolve) => setTimeout(resolve, 5));
        controller.enqueue(encoder.encode('data: {"delta":"one"}\n\n'));
        await new Promise((resolve) => setTimeout(resolve, 5));
        controller.enqueue(encoder.encode('data: {"delta":"two"}\n\ndata: [DONE]\n\n'));
        controller.close();
      },
    });
    jest.spyOn(global, 'fetch').mockResolvedValue(new Response(streamBody, { status: 200 }));
    const transport = new Transport({ apiToken: 'test-token', maxRetries: 0 });

    const chunks: string[] = [];
    for await (const chunk of transport.requestStream('POST', '/openai/chat/completions', {
      json: { model: 'test', stream: true },
      timeout: 8,
    })) {
      chunks.push(chunk);
    }

    expect(chunks).toEqual(['{"delta":"one"}', '{"delta":"two"}']);
  });

  it('preserves TimeoutError when stream cancellation also fails', async () => {
    jest.useFakeTimers();
    const cancel = jest.fn().mockRejectedValue(new DOMException('aborted', 'AbortError'));
    const reader = {
      read: jest.fn().mockImplementation(
        () => new Promise((_, reject) => setTimeout(() => reject(new DOMException('aborted', 'AbortError')), 10))
      ),
      cancel,
    };
    const body = { getReader: () => reader } as unknown as ReadableStream<Uint8Array>;
    jest.spyOn(global, 'fetch').mockResolvedValue({ status: 200, body } as Response);
    const transport = new Transport({ apiToken: 'test-token', maxRetries: 0 });

    const result = (async () => {
      for await (const _chunk of transport.requestStream('GET', '/stream', { timeout: 5 })) {
        // No chunks expected.
      }
    })();
    const assertion = expect(result).rejects.toBeInstanceOf(TimeoutError);
    await jest.advanceTimersByTimeAsync(10);

    await assertion;
    expect(cancel).toHaveBeenCalledTimes(1);
    jest.useRealTimers();
  });

  it('maps aborted uploads to the SDK TimeoutError', async () => {
    jest.spyOn(global, 'fetch').mockRejectedValue(new DOMException('aborted', 'AbortError'));
    const transport = new Transport({ apiToken: 'test-token', maxRetries: 0 });

    await expect(transport.upload('/api/v1/files/', new Uint8Array([1]), 'test.txt')).rejects.toBeInstanceOf(
      TimeoutError
    );
  });
});