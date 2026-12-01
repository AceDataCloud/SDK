import { AceDataCloud, APIError, TaskHandle } from '../src';

const baseURL = 'https://example.test';
const token = 'fixture-token';
const originalFetch = global.fetch;
const clips = Array.from({ length: 6 }, (_, index) => `https://example.test/clip-${index}.mp3`);
const audioUrl = 'https://example.test/source.mp3';
const project = { id: 'project-fixture', versionId: 'original-revision' };
const projectBody = { id: project.id, version_id: project.versionId };
const savedProjectBody = { id: project.id, version_id: 'saved-revision' };
const modelBody = { id: 'original-model', status: 'ready' };
const source = { ...project, sourceAudioId: 'original-source', startSeconds: 0, endSeconds: 10 };
const sourceBody = { ...projectBody, source_audio_id: source.sourceAudioId, start_seconds: 0, end_seconds: 10 };

type WireCase = {
  name: string;
  path: '/suno/custom-models' | '/suno/projects';
  body: Record<string, unknown>;
  key: 'required' | 'optional' | 'none';
  result: 'direct' | 'task';
  response: Record<string, unknown>;
  invoke: (client: AceDataCloud, idempotencyKey: string) => Promise<Record<string, unknown> | TaskHandle>;
};

const actions: WireCase[] = [
  {
    name: 'custom model create', path: '/suno/custom-models', key: 'optional', result: 'direct',
    body: { action: 'create', name: 'Fixture model', audio_urls: clips },
    response: { success: true, id: 'original-model', task_id: 'training-fixture', status: 'queued' },
    invoke: (client, idempotencyKey) => client.suno.createCustomModel({ name: 'Fixture model', audioUrls: clips, idempotencyKey }),
  },
  {
    name: 'custom model generate', path: '/suno/custom-models', key: 'none', result: 'task',
    body: { action: 'generate', id: 'original-model', title: 'Fixture song', lyric: 'Fixture verse', style_influence: 0, async: true },
    response: { success: true, data: [{ id: 'audio-fixture', audio_url: audioUrl }] },
    invoke: (client) => client.suno.generateWithCustomModel({
      id: 'original-model', title: 'Fixture song', lyric: 'Fixture verse', styleInfluence: 0, async: true,
    }),
  },
  {
    name: 'custom model retrieve', path: '/suno/custom-models', key: 'none', result: 'direct',
    body: { action: 'retrieve', id: 'original-model' },
    response: { success: true, data: modelBody },
    invoke: (client) => client.suno.getCustomModel({ id: 'original-model' }),
  },
  {
    name: 'custom model retrieve_batch', path: '/suno/custom-models', key: 'none', result: 'direct',
    body: { action: 'retrieve_batch', status: 'ready', limit: 10, offset: 0 },
    response: { success: true, data: { items: [modelBody], count: 1 } },
    invoke: (client) => client.suno.listCustomModels({ status: 'ready', limit: 10, offset: 0 }),
  },
  {
    name: 'custom model delete', path: '/suno/custom-models', key: 'none', result: 'direct',
    body: { action: 'delete', id: 'original-model' },
    response: { success: true, data: { ...modelBody, status: 'archived', capacity_released: false } },
    invoke: (client) => client.suno.archiveCustomModel({ id: 'original-model' }),
  },
  {
    name: 'project create', path: '/suno/projects', key: 'required', result: 'direct',
    body: { action: 'create', title: 'Fixture project' },
    response: { success: true, data: projectBody },
    invoke: (client, idempotencyKey) => client.suno.createProject({ title: 'Fixture project', idempotencyKey }),
  },
  {
    name: 'project retrieve', path: '/suno/projects', key: 'optional', result: 'direct',
    body: { action: 'retrieve', id: project.id },
    response: { success: true, data: projectBody },
    invoke: (client, idempotencyKey) => client.suno.getProject({ id: project.id, idempotencyKey }),
  },
  {
    name: 'project save', path: '/suno/projects', key: 'required', result: 'direct',
    body: { action: 'save', ...projectBody, state: { tracks: [], tempo: 120 } },
    response: { success: true, task_id: 'save-receipt', data: savedProjectBody },
    invoke: (client, idempotencyKey) => client.suno.saveProject({ ...project, state: { tracks: [], tempo: 120 }, idempotencyKey }),
  },
  {
    name: 'project upload', path: '/suno/projects', key: 'required', result: 'task',
    body: { action: 'upload', ...projectBody, audio_url: audioUrl, async: true },
    response: { success: true, data: { id: project.id, candidate: { id: 'uploaded-fixture' } } },
    invoke: (client, idempotencyKey) => client.suno.uploadProjectAudio({ ...project, audioUrl, idempotencyKey }),
  },
  {
    name: 'project add_track', path: '/suno/projects', key: 'required', result: 'task',
    body: { action: 'add_track', ...projectBody, audio_id: 'original-audio', gain: 0, async: true },
    response: { success: true, data: savedProjectBody },
    invoke: (client, idempotencyKey) => client.suno.addProjectTrack({ ...project, audioId: 'original-audio', gain: 0, idempotencyKey }),
  },
  {
    name: 'project generate_track', path: '/suno/projects', key: 'required', result: 'task',
    body: {
      action: 'generate_track', ...sourceBody, model: 'chirp-v6-mini', render_audio_id: 'original-render',
      stem_control_tags: 'vocals', instrumental: false, async: true,
    },
    response: { success: true, data: { ...projectBody, candidates: [{ id: 'generated-fixture' }] } },
    invoke: (client, idempotencyKey) => client.suno.generateProjectTrack({
      ...source, model: 'chirp-v6-mini', renderAudioId: 'original-render', stemControlTags: 'vocals', instrumental: false, idempotencyKey,
    }),
  },
  {
    name: 'project replace_section', path: '/suno/projects', key: 'required', result: 'task',
    body: { action: 'replace_section', ...sourceBody, model: 'chirp-v6', replacement_lyrics: 'Fixture verse', fixed: false, async: true },
    response: { success: true, data: { ...projectBody, candidates: [{ id: 'replacement-fixture' }] } },
    invoke: (client, idempotencyKey) => client.suno.replaceProjectSection({
      ...source, model: 'chirp-v6', replacementLyrics: 'Fixture verse', fixed: false, idempotencyKey,
    }),
  },
  {
    name: 'project commit_candidate', path: '/suno/projects', key: 'required', result: 'task',
    body: {
      action: 'commit_candidate', ...projectBody, operation_id: 'original-operation', candidate_id: 'original-candidate',
      track_id: 'original-track', start_beats: 0, async: true,
    },
    response: { success: true, data: savedProjectBody },
    invoke: (client, idempotencyKey) => client.suno.commitProjectCandidate({
      ...project, operationId: 'original-operation', candidateId: 'original-candidate', trackId: 'original-track', startBeats: 0, idempotencyKey,
    }),
  },
  {
    name: 'project remove_track', path: '/suno/projects', key: 'required', result: 'direct',
    body: { action: 'remove_track', ...projectBody, track_id: 'original-track' },
    response: {
      success: true, task_id: 'remove-receipt',
      data: { ...savedProjectBody, removed_track_id: 'original-track' },
    },
    invoke: (client, idempotencyKey) => client.suno.removeProjectTrack({ ...project, trackId: 'original-track', idempotencyKey }),
  },
  {
    name: 'project render', path: '/suno/projects', key: 'required', result: 'task',
    body: { action: 'render', ...projectBody, title: 'Fixture render', start_beats: 0, async: false },
    response: { success: true, data: { id: project.id, audio_url: 'https://example.test/render.mp3' } },
    invoke: (client, idempotencyKey) => client.suno.renderProject({
      ...project, title: 'Fixture render', startBeats: 0, async: false, idempotencyKey,
    }),
  },
];

function clientWithFetch(maxRetries = 0) {
  const fetchMock = jest.fn().mockRejectedValue(new Error('Unexpected mock request'));
  global.fetch = fetchMock;
  return { client: new AceDataCloud({ apiToken: token, baseURL, maxRetries }), fetchMock };
}

function expectRequest(fetchMock: jest.Mock, index: number, path: string, body: Record<string, unknown>, key: string | null) {
  const [url, request] = fetchMock.mock.calls[index];
  const headers = new Headers(request.headers);
  expect(url).toBe(baseURL + path);
  expect(request.method).toBe('POST');
  expect(JSON.parse(request.body)).toEqual(body);
  expect(headers.get('authorization')).toBe(`Bearer ${token}`);
  expect(headers.get('idempotency-key')).toBe(key);
}

afterEach(() => { global.fetch = originalFetch; });

it.each(actions)('sends the $name wire contract', async (action) => {
  const { client, fetchMock } = clientWithFetch();
  const key = `stable-${action.name.replace(/ /g, '-')}`;
  const taskId = `task-${key}`;
  const envelope = action.response;
  const completed = { id: taskId, finished_at: 10, response: envelope };
  fetchMock.mockResolvedValueOnce(Response.json(action.result === 'task' ? { task_id: taskId, trace_id: 'original-trace' } : envelope));
  if (action.result === 'task') fetchMock.mockResolvedValueOnce(Response.json(completed));

  const result = await action.invoke(client, key);
  expectRequest(fetchMock, 0, action.path, action.body, action.key === 'none' ? null : key);
  expect(fetchMock).toHaveBeenCalledTimes(1);
  if (action.result === 'direct') {
    expect(result).toEqual(envelope);
    return;
  }

  expect(result).toBeInstanceOf(TaskHandle);
  const task = result as TaskHandle;
  expect(task.id).toBe(taskId);
  expect(task.done).toBe(false);
  await expect(task.wait({ pollInterval: 0, maxWait: 1 })).resolves.toEqual(completed);
  expect(fetchMock).toHaveBeenCalledTimes(2);
  expectRequest(fetchMock, 1, '/suno/tasks', { action: 'retrieve', id: taskId }, null);
});

it.each(actions.filter((action) => action.key === 'required'))('rejects a blank key for $name before fetch', async (action) => {
  const { client, fetchMock } = clientWithFetch();
  await expect(action.invoke(client, '   ')).rejects.toThrow('Idempotency-Key');
  expect(fetchMock).not.toHaveBeenCalled();
});

it.each(actions.filter((action) => action.key === 'required'))('surfaces a consumed-key conflict for $name', async (action) => {
  const { client, fetchMock } = clientWithFetch(2);
  const consumedKey = `previous-payload-${action.name.replace(/ /g, '-')}`;
  const conflict = { error: { code: 'idempotency_key_conflict', message: 'Fixture key belongs to a different payload', retryable: false }, trace_id: 'conflict-trace' };
  fetchMock.mockResolvedValueOnce(Response.json(conflict, { status: 409 }));
  await expect(action.invoke(client, consumedKey)).rejects.toMatchObject({
    statusCode: 409, code: 'idempotency_key_conflict', traceId: 'conflict-trace', body: conflict,
  });
  expect(fetchMock).toHaveBeenCalledTimes(1);
  expectRequest(fetchMock, 0, action.path, action.body, consumedKey);
});

it.each(actions.filter((action) => action.key !== 'required'))('surfaces a validation response for $name', async (action) => {
  const { client, fetchMock } = clientWithFetch();
  const key = 'caller-optional-key';
  const rejection = { error: { code: 'bad_request', message: 'Fixture rejected' }, trace_id: 'validation-trace' };
  fetchMock.mockResolvedValueOnce(Response.json(rejection, { status: 400 }));
  await expect(action.invoke(client, key)).rejects.toMatchObject({
    statusCode: 400, code: 'bad_request', traceId: 'validation-trace', body: rejection,
  });
  expect(fetchMock).toHaveBeenCalledTimes(1);
  expectRequest(fetchMock, 0, action.path, action.body, action.key === 'optional' ? key : null);
});

it('omits optional idempotency keys when the caller provides none', async () => {
  const { client, fetchMock } = clientWithFetch();
  fetchMock.mockResolvedValueOnce(Response.json({ id: 'model-fixture', task_id: 'training-fixture', status: 'queued' }));
  fetchMock.mockResolvedValueOnce(Response.json({ success: true, data: projectBody }));
  await expect(client.suno.createCustomModel({ name: 'Fixture model', audioUrls: clips })).resolves.toMatchObject({
    id: 'model-fixture', task_id: 'training-fixture',
  });
  await client.suno.getProject({ id: project.id });
  expectRequest(fetchMock, 0, '/suno/custom-models', { action: 'create', name: 'Fixture model', audio_urls: clips }, null);
  expectRequest(fetchMock, 1, '/suno/projects', { action: 'retrieve', id: project.id }, null);
});

it('uses the completed custom-model response when async is omitted', async () => {
  const { client, fetchMock } = clientWithFetch();
  const output = 'https://example.test/song.mp3';
  const response = { success: true, task_id: 'immediate-song', data: [{ id: 'audio-fixture', audio_url: output }] };
  fetchMock.mockResolvedValueOnce(Response.json(response));
  const task = await client.suno.generateWithCustomModel({ id: 'original-model', instrumental: true });
  expect(task.id).toBe('immediate-song');
  expect(task.done).toBe(true);
  await expect(task.wait()).resolves.toEqual({ response });
  expect(task.urls()).toEqual([output]);
  expect(fetchMock).toHaveBeenCalledTimes(1);
  expectRequest(fetchMock, 0, '/suno/custom-models', { action: 'generate', id: 'original-model', instrumental: true }, null);
});

it('preserves the service error and original key when submission fails', async () => {
  const { client, fetchMock } = clientWithFetch(2);
  const failure = { error: { code: 'api_error', message: 'Fixture service error', retryable: false }, trace_id: 'error-trace' };
  fetchMock.mockResolvedValueOnce(Response.json(failure, { status: 500 }));
  const submission = client.suno.createProject({ title: 'Fixture project', idempotencyKey: 'stable-error-key' });
  await expect(submission).rejects.toBeInstanceOf(APIError);
  await expect(submission).rejects.toMatchObject({ statusCode: 500, code: 'api_error', traceId: 'error-trace', body: failure });
  expect(fetchMock).toHaveBeenCalledTimes(1);
  expectRequest(fetchMock, 0, '/suno/projects', { action: 'create', title: 'Fixture project' }, 'stable-error-key');
});
