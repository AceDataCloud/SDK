import { Minimax } from '../src/resources/providers/minimax';
import { TaskHandle, taskStatus } from '../src/runtime/tasks';

describe('Minimax provider', () => {
  it('submits the documented video request and returns a task handle', async () => {
    const request = jest.fn().mockResolvedValue({ task_id: 'minimax-1' });
    const minimax = new Minimax({ request } as any);

    const task = await minimax.generate({
      model: 'MiniMax-H3',
      content: [{ type: 'text', text: 'A cat' }],
      resolution: '2K',
      duration: 5,
      ratio: '16:9',
    });

    expect(task).toBeInstanceOf(TaskHandle);
    expect(task.id).toBe('minimax-1');
    expect(request).toHaveBeenCalledWith('POST', '/minimax/videos', {
      json: {
        model: 'MiniMax-H3',
        content: [{ type: 'text', text: 'A cat' }],
        resolution: '2K',
        duration: 5,
        ratio: '16:9',
        async: true,
      },
    });
  });

  const prompt = {
    id: 'prompt-fixture', task_type: 'h3_context_ir', status: 'succeeded',
    content: { prompt: 'Enhanced fixture prompt' },
  };
  const promptRequest = {
    model: 'MiniMax-H3' as const, content: [{ type: 'text', text: 'A paper boat' }],
    duration: 5, ratio: '16:9' as const,
  };

  it('completes synchronous prompt enhancement without polling', async () => {
    const request = jest.fn().mockResolvedValue({ task: prompt });
    const minimax = new Minimax({ request } as any);
    const handle = await minimax.prompt_enhancement({ ...promptRequest, async: false });
    expect(handle.id).toBe('prompt-fixture');
    expect(handle.done).toBe(true);
    expect(handle.urls()).toEqual([]);
    expect(await handle.wait()).toEqual({ response: { task: prompt } });
    expect(request).toHaveBeenCalledTimes(1);
    expect(request).toHaveBeenCalledWith('POST', '/minimax/prompt-enhancement', { json: { ...promptRequest, async: false } });
  });

  it('polls asynchronously for the original prompt task', async () => {
    const completed = { response: { task: prompt } };
    const request = jest.fn().mockResolvedValueOnce({ task_id: 'prompt-fixture' }).mockResolvedValueOnce(completed);
    const minimax = new Minimax({ request } as any);
    const handle = await minimax.prompt_enhancement({ ...promptRequest, callbackUrl: 'https://example.test/complete' });
    expect(handle.done).toBe(false);
    expect(await handle.wait({ pollInterval: 0, maxWait: 1 })).toEqual(completed);
    expect(handle.done).toBe(true);
    expect(handle.urls()).toEqual([]);
    expect(taskStatus(completed)).toBe('succeeded');
    expect(request).toHaveBeenNthCalledWith(1, 'POST', '/minimax/prompt-enhancement', {
      json: { ...promptRequest, async: true, callback_url: 'https://example.test/complete' },
    });
    expect(request).toHaveBeenNthCalledWith(2, 'POST', '/minimax/tasks', { json: { id: 'prompt-fixture', action: 'retrieve' } });
  });

  const content = [
    { type: 'text', text: 'A paper boat' },
    { type: 'video_url', role: 'base_video', video_url: { url: 'https://example.test/base.mp4' } },
  ];
  it.each([
    [{ sourceTaskId: 'completed-768p' }, { source_task_id: 'completed-768p' }],
    [{ content }, { content }],
  ])('regenerates one source and queries the new task ID', async (source, body) => {
    const completed = { response: { task: {
      id: 'new-2k', task_type: 'regeneration', status: 'succeeded', content: { url: 'https://example.test/result.mp4' },
    } } };
    const request = jest.fn().mockResolvedValueOnce({ task_id: 'new-2k' }).mockResolvedValueOnce(completed);
    const minimax = new Minimax({ request } as any);
    const handle = await minimax.regenerate({ model: 'MiniMax-H3', resolution: '2K', ...source });
    expect(handle.id).toBe('new-2k');
    expect(await handle.wait({ pollInterval: 0, maxWait: 1 })).toEqual(completed);
    expect(handle.urls()).toEqual(['https://example.test/result.mp4']);
    expect(request).toHaveBeenNthCalledWith(1, 'POST', '/minimax/regenerate', {
      json: { model: 'MiniMax-H3', resolution: '2K', async: true, aigc_watermark: false, ...body },
    });
    expect(request).toHaveBeenNthCalledWith(2, 'POST', '/minimax/tasks', { json: { id: 'new-2k', action: 'retrieve' } });
  });

  it('requires an actual output for a successful MiniMax task', () => {
    expect(taskStatus({ response: { task: { ...prompt, task_type: 'regeneration' } } })).toBe('failed');
    expect(taskStatus({ response: { task: { ...prompt, status: 'failed' } } })).toBe('failed');
    expect(taskStatus({ response: { task: { ...prompt, content: { prompt: ' ' } } } })).toBe('failed');
  });
});
