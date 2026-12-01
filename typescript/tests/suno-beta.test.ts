import { Suno } from '../src/resources/providers/suno';

it('keeps project writes keyed and polls the original task', async () => {
  const request = jest.fn()
    .mockResolvedValueOnce({ success: true, data: { id: 'project' } })
    .mockResolvedValueOnce({ success: true, data: { id: 'project' } })
    .mockResolvedValueOnce({ task_id: 'original-task', trace_id: 'trace-fixture' })
    .mockResolvedValueOnce({ id: 'original-task', finished_at: 10, response: { success: true } });
  const suno = new Suno({ request } as any);
  await expect(suno.createProject({ title: 'Fixture', idempotencyKey: '   ' })).rejects.toThrow('Idempotency-Key');
  expect(request).not.toHaveBeenCalled();
  await expect(suno.createProject({ title: 'Fixture', idempotencyKey: 'caller-key' })).resolves.toMatchObject({ data: { id: 'project' } });
  await suno.getProject({ id: 'project' });
  const task = await suno.addProjectTrack({ id: 'project', versionId: 'revision', audioId: 'audio', gain: 0, async: false, idempotencyKey: 'caller-track-key' });
  expect(task.id).toBe('original-task');
  await expect(task.wait()).resolves.toMatchObject({ response: { success: true } });
  expect(request.mock.calls.slice(0, 3)).toEqual([
    ['POST', '/suno/projects', { json: { action: 'create', title: 'Fixture' }, headers: { 'Idempotency-Key': 'caller-key' } }],
    ['POST', '/suno/projects', { json: { action: 'retrieve', id: 'project' }, headers: {} }],
    ['POST', '/suno/projects', { json: { action: 'add_track', id: 'project', version_id: 'revision', audio_id: 'audio', gain: 0, async: false }, headers: { 'Idempotency-Key': 'caller-track-key' } }],
  ]);
  expect(request).toHaveBeenLastCalledWith('POST', '/suno/tasks', { json: { action: 'retrieve', id: 'original-task' } });
});

it('keeps custom-model IDs and leaves the generation async default to the API', async () => {
  const request = jest.fn()
    .mockResolvedValueOnce({ id: 'model', task_id: 'training', status: 'queued' })
    .mockResolvedValueOnce({ task_id: 'song' });
  const suno = new Suno({ request } as any);
  const clips = Array.from({ length: 6 }, (_, index) => `https://example.test/clip-${index}.mp3`);
  await expect(suno.createCustomModel({ name: 'Fixture', audioUrls: clips, idempotencyKey: 'caller-model-key' }))
    .resolves.toMatchObject({ id: 'model', task_id: 'training' });
  expect(request).toHaveBeenLastCalledWith('POST', '/suno/custom-models', {
    json: { action: 'create', name: 'Fixture', audio_urls: clips }, headers: { 'Idempotency-Key': 'caller-model-key' },
  });
  const task = await suno.generateWithCustomModel({ id: 'model', title: 'Fixture' });
  expect(task.id).toBe('song');
  expect(request).toHaveBeenLastCalledWith('POST', '/suno/custom-models', { json: { action: 'generate', id: 'model', title: 'Fixture' } });
});
