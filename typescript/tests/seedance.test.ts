import { Seedance } from '../src/resources/providers/seedance';
import { TaskHandle } from '../src/runtime/tasks';

describe('Seedance provider', () => {
  it('serializes the Seedance 2.5 public contract', async () => {
    const request = jest.fn().mockResolvedValue({ task_id: 'seedance-25' });
    const seedance = new Seedance({ request } as any);
    const task = await seedance.generate({
      model: 'doubao-seedance-2-5-260628',
      content: [{ type: 'text', text: 'Extend the scene' }],
      duration: 30,
      camerafixed: true,
      omniReferenceTaskType: 'extend',
      outputFormat: 'mov',
      tools: [{ type: 'web_search' }],
    });
    expect(task).toBeInstanceOf(TaskHandle);
    expect(request).toHaveBeenCalledWith('POST', '/seedance/videos', {
      json: expect.objectContaining({
        model: 'doubao-seedance-2-5-260628',
        duration: 30,
        camerafixed: true,
        omni_reference_task_type: 'extend',
        output_format: 'mov',
        tools: [{ type: 'web_search' }],
        async: true,
      }),
    });
    expect((request.mock.calls[0][2].json as Record<string, unknown>).camera_fixed).toBeUndefined();
  });

  it.each([undefined, false, true])('preserves the server audio default or explicit %s', async generateAudio => {
    for (const model of ['doubao-seedance-1-5-pro-251215', 'doubao-seedance-2-0-260128'] as const) {
      const request = jest.fn().mockResolvedValue({ task_id: 'seedance-audio' });
      const seedance = new Seedance({ request } as any);
      await seedance.generate({ model, content: [{ type: 'text', text: 'A scene' }], generateAudio });
      const body = request.mock.calls[0][2].json;
      expect(body).not.toHaveProperty('resolution');
      if (generateAudio === undefined) expect(body).not.toHaveProperty('generate_audio');
      else expect(body.generate_audio).toBe(generateAudio);
    }
  });

  it('does not send Seedance 2.5 defaults to 2.0', async () => {
    const request = jest.fn().mockResolvedValue({ task_id: 'seedance-20' });
    const seedance = new Seedance({ request } as any);
    await seedance.generate({
      model: 'doubao-seedance-2-0-260128',
      content: [{ type: 'text', text: 'A scene' }],
    });
    expect(request.mock.calls[0][2].json.output_format).toBeUndefined();
  });
});
