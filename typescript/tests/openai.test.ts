import { AiChat, AiChatModel } from '../src/resources/aichat';
import { Chat } from '../src/resources/chat';
import { OpenAI } from '../src/resources/openai';
import { NanoBanana, NanoBananaGenerateOptions } from '../src/resources/providers/nano-banana';
import { Localization } from '../src/resources/providers/localization';
import { TaskHandle } from '../src/runtime/tasks';
import { Transport } from '../src/runtime/transport';

describe('AI Chat conversation actions', () => {
  it.each<Parameters<AiChat['create']>[0]>([
    { model: 'gpt-5.5', question: 'Hello' },
    { action: 'chat', model: 'gpt-5.5', question: 'Hello', stateful: true },
    { action: 'retrieve', id: 'conversation-id' },
    { action: 'retrieve_batch', ids: ['conversation-id'] },
    { action: 'retrieve_batch', user_id: 'user-id' },
    { action: 'retrieve_batch', application_id: 'application-id' },
    { action: 'update', id: 'conversation-id', title: '', messages: [] },
    { action: 'delete', id: 'conversation-id' },
  ])('forwards only supplied fields for %j', async (options) => {
    const response = {};
    const request = jest.fn().mockResolvedValue(response);
    expect(await new AiChat({ request } as any).create(options)).toBe(response);
    expect(request).toHaveBeenCalledTimes(1);
    expect(request.mock.calls[0]).toStrictEqual(['POST', '/aichat/conversations', { json: options }]);
  });
});

const compatibleModels: AiChatModel[] = ['gpt-5.6-sol-fast', 'gpt-6.1-terra', 'gpt-6.3-astra', 'gpt-6.2-astra', 'gpt-6.2-sol'];

describe.each(compatibleModels)('Public compatible model %s', (model) => {
  it.each(['completions', 'responses', 'messages', 'aichat'])(
    'preserves the public model ID in %s requests',
    async (operation) => {
      const request = jest.fn().mockResolvedValue({});
      const transport = { request } as any;
      const openai = new OpenAI(transport);
      const messages = [{ role: 'user', content: 'Hello' }];
      let path: string;
      let body: Record<string, unknown>;
      switch (operation) {
        case 'completions':
          path = '/openai/chat/completions';
          body = { model, messages };
          await openai.chat.completions.create({ model, messages });
          break;
        case 'responses':
          path = '/openai/responses';
          body = { model, input: 'Hello' };
          await openai.responses.create({ model, input: 'Hello' });
          break;
        case 'messages':
          path = '/v1/messages';
          body = { model, messages, max_tokens: 64 };
          await new Chat(transport).messages.create({ model, messages, maxTokens: 64 });
          break;
        default:
          path = '/aichat/conversations';
          body = { model, question: 'Hello' };
          await new AiChat(transport).create({ model, question: 'Hello' });
      }
      expect(request).toHaveBeenCalledTimes(1);
      expect(request).toHaveBeenCalledWith('POST', path, { json: body });
    }
  );

  it.each(['completions', 'responses', 'messages'])(
    'preserves the public model ID in streaming %s requests',
    async (operation) => {
      const requestStream = jest.fn().mockImplementation(async function* () {});
      const transport = { requestStream } as any;
      const openai = new OpenAI(transport);
      const messages = [{ role: 'user', content: 'Hello' }];
      const stream = operation === 'completions'
        ? await openai.chat.completions.create({ model, messages, stream: true })
        : operation === 'responses'
          ? await openai.responses.create({ model, input: 'Hello', stream: true })
          : await new Chat(transport).messages.create({ model, messages, maxTokens: 64, stream: true });
      for await (const chunk of stream) {
        throw new Error(`Unexpected chunk: ${JSON.stringify(chunk)}`);
      }
      const path = operation === 'completions' ? '/openai/chat/completions'
        : operation === 'responses' ? '/openai/responses' : '/v1/messages';
      const body = operation === 'responses' ? { input: 'Hello' }
        : operation === 'messages' ? { messages, max_tokens: 64 } : { messages };
      expect(requestStream).toHaveBeenCalledTimes(1);
      expect(requestStream).toHaveBeenCalledWith('POST', path, {
        json: { model, ...body, stream: true },
      });
    }
  );
});

describe('Fable 5.2 Messages', () => {
  it.each([false, true])('preserves effort and automatic tool choice with stream=%s', async (streaming) => {
    const request = jest.fn().mockResolvedValue({});
    const requestStream = jest.fn().mockImplementation(async function* () {});
    const chat = new Chat({ request, requestStream } as any);
    const options = {
      model: 'claude-fable-5-2', messages: [], maxTokens: 4096,
      output_config: { effort: 'high' }, tool_choice: { type: 'auto' },
    };
    const body = {
      model: options.model, messages: [], max_tokens: 4096,
      output_config: options.output_config, tool_choice: options.tool_choice,
    };
    if (streaming) {
      const stream = await chat.messages.create({ ...options, stream: true });
      for await (const chunk of stream) {
        throw new Error(`Unexpected chunk: ${JSON.stringify(chunk)}`);
      }
      expect(requestStream).toHaveBeenCalledWith('POST', '/v1/messages', {
        json: { ...body, stream: true },
      });
      expect(request).not.toHaveBeenCalled();
    } else {
      await chat.messages.create(options);
      expect(request).toHaveBeenCalledWith('POST', '/v1/messages', { json: body });
      expect(requestStream).not.toHaveBeenCalled();
    }
  });
});

describe('Messages structured output', () => {
  it.each([false, true])('preserves output_config.format with stream=%s', async (streaming) => {
    const request = jest.fn().mockResolvedValue({});
    const requestStream = jest.fn().mockImplementation(async function* () {});
    const chat = new Chat({ request, requestStream } as any);
    const body = {
      model: 'claude-sonnet-5-5',
      messages: [{ role: 'user', content: 'Return a JSON object.' }],
      output_config: { format: { type: 'json_schema', schema: { type: 'object' } } },
    };
    if (streaming) {
      const stream = await chat.messages.create({ ...body, stream: true });
      for await (const chunk of stream) {
        throw new Error(`Unexpected chunk: ${JSON.stringify(chunk)}`);
      }
      expect(requestStream).toHaveBeenCalledWith('POST', '/v1/messages', {
        json: { ...body, max_tokens: 4096, stream: true },
      });
      expect(request).not.toHaveBeenCalled();
    } else {
      await chat.messages.create(body);
      expect(request).toHaveBeenCalledWith('POST', '/v1/messages', {
        json: { ...body, max_tokens: 4096 },
      });
      expect(requestStream).not.toHaveBeenCalled();
    }
  });
});

describe('Public Chat Completions models', () => {
  it.each([
    { model: 'claude-opus-5-5', n: 1, tool_choice: 'auto' },
    { model: 'gemini-4-argon', max_tokens: 32768 },
    { model: 'kimi-k3.1-pro', reasoning_effort: 'low' },
    { model: 'kimi-k3.1-pro', reasoning_effort: 'high' },
    { model: 'kimi-k3.1-pro', reasoning_effort: 'max' },
    { model: 'kimi-k3', reasoning_effort: 'max' },
  ])('passes through $model and its options without injecting defaults', async (options) => {
    const request = jest.fn().mockResolvedValue({});
    const requestStream = jest.fn().mockImplementation(async function* () {});
    const openai = new OpenAI({ request, requestStream } as any);
    const body = { ...options, messages: [{ role: 'user', content: 'Hello' }] };

    await openai.chat.completions.create(body);
    expect(request).toHaveBeenCalledTimes(1);
    expect(request).toHaveBeenCalledWith('POST', '/openai/chat/completions', { json: body });

    const stream = await openai.chat.completions.create({ ...body, stream: true });
    for await (const chunk of stream) {
      throw new Error(`Unexpected chunk: ${JSON.stringify(chunk)}`);
    }
    expect(requestStream).toHaveBeenCalledTimes(1);
    expect(requestStream).toHaveBeenCalledWith('POST', '/openai/chat/completions', {
      json: { ...body, stream: true },
    });
  });
});

describe.each(['nano-banana-2.1', 'nano-banana-3'] as const)('%s native images', (model) => {
  it.each(['generate', 'edit'] as const)(
    'serializes %s at every supported resolution',
    async (action) => {
      for (const resolution of ['1K', '2K', '4K'] as const) {
        const request = jest.fn().mockResolvedValue({});
        const nanoBanana = new NanoBanana({ request } as any);
        const options: NanoBananaGenerateOptions = {
          action,
          model,
          prompt: 'A vase',
          resolution,
          aspectRatio: '1:1',
        };
        if (action === 'edit') options.imageUrls = ['https://example.com/vase.png'];

        const task = await nanoBanana.generate(options);

        expect(task).toBeInstanceOf(TaskHandle);
        expect(request).toHaveBeenCalledTimes(1);
        expect(request).toHaveBeenCalledWith('POST', '/nano-banana/images', {
          json: {
            action,
            model,
            prompt: 'A vase',
            resolution,
            aspect_ratio: '1:1',
            ...(action === 'edit' ? { image_urls: options.imageUrls } : {}),
            count: 1,
            async: true,
          },
        });
      }
    }
  );

  it.each(['auto', '21:9', '5:4', '4:5', '1:4', '4:1', '1:8', '8:1'] as const)(
    'preserves aspect ratio %s', async (aspectRatio) => {
      const request = jest.fn().mockResolvedValue({});
      const options: NanoBananaGenerateOptions = {
        action: 'generate', model, prompt: 'A vase', aspectRatio,
      };
      await new NanoBanana({ request } as any).generate(options);
      expect(request.mock.calls[0][2].json.aspect_ratio).toBe(aspectRatio);
    },
  );

  it('preserves backend defaults and only advertises published variants', async () => {
    type Model = NanoBananaGenerateOptions['model'];
    const official21IsSupported: 'nano-banana-2.1:official' extends Model ? true : false = false;
    const official3IsSupported: 'nano-banana-3:official' extends Model ? true : false = false;
    const official2: Model = 'nano-banana-2:official';
    expect(official21IsSupported).toBe(false);
    expect(official3IsSupported).toBe(false);
    expect(official2).toBe('nano-banana-2:official');
    const request = jest.fn().mockResolvedValue({});

    await new NanoBanana({ request } as any).generate({ action: 'generate', prompt: 'A vase' });

    expect(request.mock.calls[0][2].json).not.toHaveProperty('model');
    expect(request.mock.calls[0][2].json).not.toHaveProperty('resolution');
    expect(request.mock.calls[0][2].json).not.toHaveProperty('background');
    expect(request.mock.calls[0][2].json).not.toHaveProperty('layers');
  });
});

describe('Localization current public model', () => {
  it.each([undefined, 'gpt-4o-mini'] as const)('uses the public default with model=%s', async (model) => {
    const request = jest.fn().mockResolvedValue({});
    const input = { title: 'Hello' };
    await new Localization({ request } as any).translate({ input, locale: 'en', extension: 'json', model });
    expect(request).toHaveBeenCalledWith('POST', '/localization/translate', {
      json: { input, locale: 'en', extension: 'json', model: 'gpt-4o-mini' },
    });
  });
});

describe('Nano Banana reference-image framing', () => {
  it.each(['nano-banana', 'nano-banana-2-lite', 'nano-banana-2', 'nano-banana-2.1', 'nano-banana-3', 'nano-banana-pro'] as const)(
    'leaves edit aspect ratio omitted for %s', async (model) => {
      const request = jest.fn().mockResolvedValue({});
      const imageUrls = ['https://example.test/input.png'];
      await new NanoBanana({ request } as any).generate({
        action: 'edit', model, prompt: 'Sharpen the image', imageUrls, resolution: '1K',
      });
      expect(request).toHaveBeenCalledWith('POST', '/nano-banana/images', {
        json: { action: 'edit', model, prompt: 'Sharpen the image', image_urls: imageUrls, resolution: '1K', count: 1, async: true },
      });
    },
  );
});

describe('Nano Banana 3 backgrounds, layers and 8K', () => {
  it.each(['generate', 'edit'] as const)('serializes %s options without substitution', async (action) => {
    const choices: Pick<NanoBananaGenerateOptions, 'resolution' | 'background' | 'layers'>[] = [
      { resolution: '8K' },
      { background: 'auto', layers: false },
      { background: 'opaque', layers: false },
      { background: 'transparent', layers: false },
      { layers: true },
      { background: 'auto', layers: true },
      { background: 'opaque', layers: true },
    ];
    for (const choice of choices) {
      const request = jest.fn().mockResolvedValue({});
      const options: NanoBananaGenerateOptions = {
        action, model: 'nano-banana-3', prompt: 'A vase', ...choice,
        ...(action === 'edit' ? { imageUrls: ['https://example.com/vase.png'] } : {}),
      };
      await new NanoBanana({ request } as any).generate(options);
      expect(request).toHaveBeenCalledTimes(1);
      expect(request).toHaveBeenCalledWith('POST', '/nano-banana/images', {
        json: {
          action, model: options.model, prompt: options.prompt, ...choice,
          ...(action === 'edit' ? { image_urls: options.imageUrls } : {}),
          count: 1, async: true,
        },
      });
    }
  });
});

describe('OpenAI resource', () => {
  it('sends multipart images and a mask with a generated boundary', async () => {
    const transport = new Transport({
      apiToken: 'test-token',
      baseURL: 'https://api.acedata.cloud',
      headers: { 'Content-Type': 'application/json' },
      maxRetries: 0,
    });
    const form = new FormData();
    form.set('prompt', 'Add a hat');
    form.set('model', 'gpt-image-2.6-flare');
    form.append('image', new Blob(['first'], { type: 'image/png' }), 'first.png');
    form.append('image', new Blob(['second'], { type: 'image/png' }), 'second.png');
    form.set('mask', new Blob(['mask'], { type: 'image/png' }), 'mask.png');
    const fetch = jest.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const request = new Request(input, init);
      expect(request.url).toBe('https://api.acedata.cloud/openai/images/edits');
      expect(request.headers.get('authorization')).toBe('Bearer test-token');
      expect(request.headers.get('content-type')).toMatch(/^multipart\/form-data; boundary=/);
      const parts = await request.formData();
      expect(parts.get('prompt')).toBe('Add a hat');
      expect(parts.get('model')).toBe('gpt-image-2.6-flare');
      const images = parts.getAll('image') as File[];
      expect(images.map(file => file.name)).toEqual(['first.png', 'second.png']);
      expect(await Promise.all(images.map(file => file.text()))).toEqual(['first', 'second']);
      expect(await (parts.get('mask') as File).text()).toBe('mask');
      return Response.json({ task_id: 'existing-fixture-id' });
    });
    try {
      await expect(new OpenAI(transport).images.edit(form)).resolves.toEqual({ task_id: 'existing-fixture-id' });
      expect(fetch).toHaveBeenCalledTimes(1);
    } finally {
      fetch.mockRestore();
    }
  });

  it.each(['text-embedding-3-small', 'text-embedding-3-large'])(
    'sends supported embedding model %s and optional parameters',
    async (model) => {
      const request = jest.fn().mockResolvedValue({});
      const openai = new OpenAI({ request } as any);

      await openai.embeddings.create({
        model,
        input: ['Hello!', 'Goodbye!'],
        encodingFormat: 'base64',
        dimensions: 256,
      });

      expect(request).toHaveBeenCalledWith('POST', '/openai/embeddings', {
        json: {
          model,
          input: ['Hello!', 'Goodbye!'],
          encoding_format: 'base64',
          dimensions: 256,
        },
      });
    }
  );

  it.each([
    'gpt-image-2.5-flare:reverse', 'gpt-image-2.5-sunburst:reverse',
    'gpt-image-2.6-flare:reverse', 'gpt-image-2.6-sunburst:reverse',
    'gpt-image-2.5-flare:official', 'gpt-image-2.5-sunburst:official', 'nano-banana-2.1',
    'gpt-image-2.6-flare:official', 'gpt-image-2.6-sunburst:official',
  ] as const)(
    'sends %s to both image endpoints',
    async (model) => {
      const request = jest.fn().mockResolvedValue({ data: [] });
      const openai = new OpenAI({ request } as any);

      await openai.images.generate({ prompt: 'A cat', model });
      await openai.images.edit({ image: 'https://example.com/cat.png', prompt: 'Add a hat', model });

      expect(request).toHaveBeenNthCalledWith(1, 'POST', '/openai/images/generations', {
        json: { prompt: 'A cat', model },
      });
      expect(request).toHaveBeenNthCalledWith(2, 'POST', '/openai/images/edits', {
        json: { image: 'https://example.com/cat.png', prompt: 'Add a hat', model },
      });
    }
  );

  it.each(['xhigh', 'max'])('passes through extended image quality %s', async (quality) => {
    for (const model of [
      'gpt-image-2.5-flare', 'gpt-image-2.5-sunburst',
      'gpt-image-2.6-flare', 'gpt-image-2.6-sunburst',
      'gpt-image-2.5-flare:reverse', 'gpt-image-2.5-sunburst:reverse',
      'gpt-image-2.6-flare:reverse', 'gpt-image-2.6-sunburst:reverse',
      'gpt-image-2.5-flare:official', 'gpt-image-2.5-sunburst:official',
      'gpt-image-2.6-flare:official', 'gpt-image-2.6-sunburst:official',
    ] as const) {
      const request = jest.fn().mockResolvedValue({});
      const openai = new OpenAI({ request } as any);
      const options = { model, prompt: 'A vase', quality };
      const editOptions = { ...options, image: 'https://example.com/vase.png' };

      await openai.images.generate(options);
      await openai.images.edit(editOptions);

      expect(request).toHaveBeenCalledTimes(2);
      expect(request).toHaveBeenNthCalledWith(1, 'POST', '/openai/images/generations', { json: options });
      expect(request).toHaveBeenNthCalledWith(2, 'POST', '/openai/images/edits', { json: editOptions });
    }
  });

  it('keeps dynamically discovered image model IDs compatible', async () => {
    const request = jest.fn().mockResolvedValue({ data: [] });
    const openai = new OpenAI({ request } as any);
    const model: string = 'future-image-model';

    await openai.images.generate({ prompt: 'A cat', model });

    expect(request).toHaveBeenCalledWith('POST', '/openai/images/generations', {
      json: { prompt: 'A cat', model },
    });
  });
});


describe('OpenAI native GIF options', () => {
  it.each(['generate', 'edit'] as const)('maps frame controls to API field names for %s', async operation => {
    const request = jest.fn().mockResolvedValue({ task_id: 'gif-task' });
    const openai = new OpenAI({ request } as any);
    const options = { model: 'gpt-image-2.6-flare', prompt: 'animate', outputFormat: 'gif', frameCount: 9, frameDurationMs: 200 };
    if (operation === 'edit') await openai.images.edit({ ...options, image: 'https://example.com/reference.png' });
    else await openai.images.generate(options);
    expect(request).toHaveBeenCalledWith('POST', '/openai/images/' + (operation === 'edit' ? 'edits' : 'generations'), { json: { model: options.model, prompt: 'animate', output_format: 'gif', frame_count: 9, frame_duration_ms: 200, ...(operation === 'edit' ? { image: 'https://example.com/reference.png' } : {}) } });
    expect(request.mock.calls[0][2].json).not.toHaveProperty('frameCount');
    expect(request.mock.calls[0][2].json).not.toHaveProperty('frameDurationMs');
  });
});


it('preserves image complexity and annotation references in typed requests', async () => {
  const request = jest.fn().mockResolvedValue({ task_id: 'same-id' });
  const openai = new OpenAI({ request } as any);
  const options = { model: 'gpt-image-2.6-flare', prompt: 'edit', image: 'https://example.test/base.png', complexity: 'low' as const, markup: { image_url: 'https://example.test/markup.png' } };
  await openai.images.edit(options);
  expect(request).toHaveBeenCalledWith('POST', '/openai/images/edits', { json: options });
});

it('passes task continuation through without requesting a total', async () => {
  const page = { items: [], has_more: false };
  const request = jest.fn().mockResolvedValue(page);
  expect(await new OpenAI({ request } as any).tasks.retrieveBatch({ cursor: 'older' })).toBe(page);
  expect(request).toHaveBeenCalledWith('POST', '/openai/tasks', { json: { action: 'retrieve_batch', cursor: 'older' } });
});
