import { TaskHandle, taskStatus } from '../src/runtime/tasks';
import { Maestro } from '../src/resources/providers/maestro';
import { NanoBanana } from '../src/resources/providers/nano-banana';

describe('Nano Banana layers', () => {
  it('queries the original task to completion and preserves layer indices', async () => {
    const completed = {
      id: 'layer-task', finished_at: 1784362571,
      response: {
        success: true, task_id: 'layer-task',
        data: [
          { prompt: 'Base', image_url: 'https://example.com/base.png', z_index: 0 },
          { prompt: 'Subject', image_url: 'https://example.com/subject.png', z_index: 1 },
          { prompt: 'Text', image_url: 'https://example.com/text.png', z_index: 2 },
        ],
      },
    };
    const request = jest.fn()
      .mockResolvedValueOnce({ task_id: 'layer-task' })
      .mockResolvedValueOnce({ id: 'layer-task', response: null })
      .mockResolvedValueOnce(completed);
    const handle = await new NanoBanana({ request } as any).generate({
      action: 'edit', model: 'nano-banana-3', prompt: 'Separate the background, subject and text',
      imageUrls: ['https://example.com/poster.png'], layers: true, count: 1,
    });
    expect(handle.done).toBe(false);
    expect(await handle.wait({ pollInterval: 0, maxWait: 1000 })).toEqual(completed);
    expect(handle.done).toBe(true);
    expect(handle.urls()).toEqual(completed.response.data.map(item => item.image_url));
    expect(request).toHaveBeenCalledTimes(3);
    for (const call of request.mock.calls.slice(1)) {
      expect(call).toEqual(['POST', '/nano-banana/tasks', { json: { id: 'layer-task', action: 'retrieve' } }]);
    }
  });
});

describe('Maestro tasks', () => {
  it.each([undefined, ['en']])('submits one language without a quality tier: %p', async (langs) => {
    const request = jest.fn().mockResolvedValue({ task_id: 'task-maestro' });
    const maestro = new Maestro({ request } as any);
    const task = await maestro.generate({
      prompt: 'Launch video', langs, duration: 300, scenario: 'drama',
      action: 'extend', refTaskId: 'task-before',
    });
    expect(task).toBeInstanceOf(TaskHandle);
    expect(task.id).toBe('task-maestro');
    expect(request).toHaveBeenCalledWith('POST', '/maestro/videos', {
      json: {
        prompt: 'Launch video', langs: langs ?? ['zh-cn'], duration: 300,
        scenario: 'drama', action: 'extend', ref_task_id: 'task-before',
        aspect: '9:16', style: 'auto', voice: 'auto', async: true,
      },
    });
    await task.get();
    expect(request).toHaveBeenLastCalledWith('POST', '/maestro/tasks', {
      json: { id: 'task-maestro', action: 'retrieve' },
    });
  });

  it.each([{ langs: [] }, { langs: ['en', 'de'] }])('rejects an invalid language count: %p', async ({ langs }) => {
    const request = jest.fn();
    const maestro = new Maestro({ request } as any);
    await expect(maestro.generate({ prompt: 'Launch video', langs })).rejects.toThrow(
      'langs must contain exactly one item',
    );
    expect(request).not.toHaveBeenCalled();
  });
});

describe('TaskHandle', () => {
  it('waits through accepted responses and completes on success data without status', async () => {
    const request = jest
      .fn()
      .mockResolvedValueOnce({ response: { success: true, task_id: 'task-1' } })
      .mockResolvedValueOnce({
        finished_at: '2026-07-18T08:16:11Z',
        response: {
          success: true,
          task_id: 'task-1',
          data: [{ image_url: 'https://cdn.example/image.png' }],
        },
      });
    const handle = new TaskHandle('task-1', '/nano-banana/tasks', { request } as any);

    const result = await handle.wait({ pollInterval: 0, maxWait: 1000 });

    expect(result).toEqual(expect.objectContaining({ response: expect.objectContaining({ success: true }) }));
    expect(request).toHaveBeenCalledTimes(2);
  });

  it('recognizes explicit terminal status', async () => {
    const request = jest.fn().mockResolvedValue({ response: { status: 'succeeded' } });
    const handle = new TaskHandle('task-1', '/tasks', { request } as any);

    await expect(handle.isCompleted()).resolves.toBe(true);
  });

  it.each([
    { response: { success: true, data: [] } },
    { response: { success: true, data: null } },
    { response: { success: false, error: 'temporary' } },
    { response: { success: false, error: null } },
    { response: null },
    { finished_at: '2026-07-18T08:16:11Z', response: { status: 'processing', success: true } },
  ])('waits without terminal status or finished_at: %p', async (state) => {
    const request = jest.fn().mockResolvedValue(state);
    const handle = new TaskHandle('task-1', '/tasks', { request } as any);

    await expect(handle.isCompleted()).resolves.toBe(false);
  });

  it.each([
    [{ finished_at: '2026-07-18T08:16:11Z', response: { success: true, data: null } }, true],
    [{ response: { finished_at: '2026-07-18T08:16:11Z', success: false } }, true],
    [{ finished_at: '2026-07-18T08:16:11Z', response: { success: null } }, false],
    [{ finished_at: '2026-07-18T08:16:11Z', response: { status: 'succeeded', success: false } }, true],
    [{ response: null, status: 'succeeded' }, true],
  ])('handles terminal shape %p', async (state, expected) => {
    const request = jest.fn().mockResolvedValue(state);
    const handle = new TaskHandle('task-1', '/tasks', { request } as any);

    await expect(handle.isCompleted()).resolves.toBe(expected);
  });
});
describe('get() records a terminal state', () => {
  // The parity fix: a caller driving its own poll loop only ever calls get(),
  // so get() is where completion must be recorded. Without it, urls() stays
  // empty after a task has plainly finished.
  const finished = {
    response: {
      success: true,
      finished_at: '2026-07-27T09:38:41Z',
      data: [{ image_url: 'https://cdn.example.com/a.png' }],
    },
  };

  it('marks the handle done and exposes the artifact', async () => {
    const transport = { request: jest.fn().mockResolvedValue(finished) } as never;
    const handle = new TaskHandle('task-1', '/flux/tasks', transport);
    expect(handle.done).toBe(false);

    await handle.get();

    expect(handle.done).toBe(true);
    expect(handle.urls()).toEqual(['https://cdn.example.com/a.png']);
    expect(handle.result).not.toBeNull();
  });

  it('leaves a running task alone', async () => {
    const transport = {
      request: jest.fn().mockResolvedValue({ response: { status: 'processing' } }),
    } as never;
    const handle = new TaskHandle('task-1', '/flux/tasks', transport);

    await handle.get();

    expect(handle.done).toBe(false);
    expect(handle.urls()).toEqual([]);
  });

  it('does not poll again once complete', async () => {
    const request = jest.fn().mockResolvedValue(finished);
    const handle = new TaskHandle('task-1', '/flux/tasks', { request } as never);

    await handle.get();
    await handle.wait();

    expect(request).toHaveBeenCalledTimes(1);
  });
});

describe('success:false without finished_at', () => {
  // hailuo answers an unavailable-model request this way. Treating it as still
  // running makes a caller poll until timeout instead of showing the reason.
  it('is terminal when the error is structured', () => {
    const state = {
      response: {
        success: false,
        error: { code: 'api_error', message: 'no channel available for minimax-t2v' },
      },
    };
    expect(taskStatus(state)).toBe('failed');
  });

  it('keeps waiting on a bare string error', () => {
    expect(taskStatus({ response: { success: false, error: 'temporary' } })).toBe('');
    expect(taskStatus({ response: { success: false, error: null } })).toBe('');
  });
});
