import { execFileSync } from 'child_process';
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'fs';
import { tmpdir } from 'os';
import { join, resolve } from 'path';
import * as sdk from '../src';
import { Wan } from '../src/resources/providers/wan';

it('does not expose the private Digital Human service', () => {
  expect(new sdk.AceDataCloud({ apiToken: 'offline' })).not.toHaveProperty('digitalhuman');
  expect(sdk).not.toHaveProperty('Digitalhuman');
});

it('sends Wan edit controls and nested media keys on the wire', async () => {
  const request = jest.fn().mockResolvedValue({ task_id: 'wan-job' });
  const wan = new Wan({ request } as unknown as ConstructorParameters<typeof Wan>[0]);
  const media = [{ type: 'video', url: 'https://example.test/source.mp4' }];
  const task = await wan.generate({ model: 'wan2.7-videoedit', audioSetting: 'origin', duration: 0, media });

  expect(task.id).toBe('wan-job');
  expect(request).toHaveBeenCalledWith('POST', '/wan/videos', {
    json: expect.objectContaining({ model: 'wan2.7-videoedit', audio_setting: 'origin', duration: 0, media }),
  });
  expect(request.mock.calls[0][2].json).not.toHaveProperty('audioSetting');
});

it('exposes typed media provider requests through both package exports', () => {
  const root = resolve(__dirname, '..');
  const temporary = mkdtempSync(join(tmpdir(), 'acedatacloud-public-package-'));
  try {
    execFileSync(process.execPath, [join(root, 'node_modules/tsup/dist/cli-default.js')], {
      cwd: root,
      stdio: 'pipe',
    });
    const packed = JSON.parse(execFileSync('npm', [
      'pack', '--ignore-scripts', '--json', '--pack-destination', temporary,
    ], { cwd: root, encoding: 'utf8' }))[0] as { filename: string };
    const installed = join(temporary, 'node_modules/@acedatacloud/sdk');
    mkdirSync(installed, { recursive: true });
    execFileSync('tar', [
      '-xzf', join(temporary, packed.filename), '-C', installed, '--strip-components=1',
    ]);
    const consumerSource = `
      // @ts-expect-error Digital Human is private, not a public package export.
      import type { Digitalhuman } from '@acedatacloud/sdk';
      import {
        AceDataCloud, Acemusic,
        type AcemusicGenerateOptions, type AcemusicLyricsOptions, type AcemusicTasksOptions,
        type AcemusicUploadAssetOptions, type AcemusicGetAssetOptions, type AcemusicListAssetsOptions,
      } from '@acedatacloud/sdk';
      const client = new AceDataCloud({ apiToken: 'offline' });
      void client.aichat.create({ model: 'gpt-5.5', question: 'Hello' });
      void client.aichat.create({ action: 'chat', model: 'gpt-5.5', question: 'Hello' });
      void client.aichat.create({ action: 'retrieve', id: 'conversation-id' });
      void client.aichat.create({ action: 'retrieve_batch', ids: ['conversation-id'] });
      void client.aichat.create({ action: 'retrieve_batch', user_id: 'user-id' });
      void client.aichat.create({ action: 'retrieve_batch', application_id: 'application-id' });
      void client.aichat.create({ action: 'update', id: 'conversation-id', title: '', messages: [] });
      void client.aichat.create({ action: 'delete', id: 'conversation-id' });
      // @ts-expect-error Chat still requires model and question.
      void client.aichat.create({});
      // @ts-expect-error Explicit chat still requires question.
      void client.aichat.create({ action: 'chat', model: 'gpt-5.5' });
      // @ts-expect-error Single-conversation actions require id.
      void client.aichat.create({ action: 'retrieve' });
      // @ts-expect-error Batch retrieval requires a selector.
      void client.aichat.create({ action: 'retrieve_batch' });
      // @ts-expect-error Sharing is not a v1 conversation action.
      void client.aichat.create({ action: 'share', id: 'conversation-id' });
      const provider: Acemusic = client.acemusic;
      const asset: AcemusicUploadAssetOptions = {type: 'midi', url: 'https://example.test/score.mid'};
      const detail: AcemusicGetAssetOptions = {id: 'asset'};
      const list: AcemusicListAssetsOptions = {type: 'image', pageSize: 10};
      void provider.uploadAsset(asset);
      void provider.getAsset(detail).then(result => result.data.id.toUpperCase());
      void provider.listAssets(list).then(result => result.items.map(item => item.type));
      void provider.generate({prompt: 'folk', assetType: 'midi', assetId: detail.id});
      const upload: AcemusicGenerateOptions = {
        action: 'upload', audioUrl: 'https://example.test/owned.mp3', audioId: 'owned-anchor',
      };
      const cover: AcemusicGenerateOptions = {
        action: 'cover', audioId: 'owned-one', lyric: '[Verse] Offline', style: 'pop', audioInfluence: 60,
      };
      const mashup: AcemusicGenerateOptions = {
        action: 'mashup', mashupAudioIds: ['owned-one', 'owned-two'], lyric: '[Verse] Offline', style: 'pop',
      };
      const lyrics: AcemusicLyricsOptions = { prompt: 'Offline lyrics' };
      const tasks: AcemusicTasksOptions = { action: 'retrieve', id: 'existing-task' };
      void provider.generate(upload);
      void client.acemusic.generate(cover);
      void client.acemusic.generate(mashup);
      void provider.lyrics(lyrics);
      void provider.tasks(tasks);
      void client.suno.generate({ prompt: 'fixture' });
      void client.happyhorse.generate({ action: 'generate', prompt: 'fixture' });
      void client.nanobanana.generate({ action: 'generate', prompt: 'fixture' });
      void client.seedance.generate({ model: 'doubao-seedance-2-5-260628', content: [{ type: 'text', text: 'fixture' }] });
      void client.seedream.generate({ model: 'doubao-seedream-5-0-pro-260628', prompt: 'fixture' });
      void client.wan.generate({ model: 'wan2.6-t2v', prompt: 'fixture' });
      void client.wan.generate({
        model: 'wan2.7-videoedit', audioSetting: 'origin', duration: 0,
        media: [{ type: 'video', url: 'https://example.test/source.mp4' }],
      });
      // @ts-expect-error Digital Human is private, not an attached provider.
      void client.digitalhuman;
      // Every attached media provider must appear in both packed client declarations.
      void [
        client.dreamina, client.fish, client.flux, client.hailuo,
        client.localization, client.luma, client.maestro, client.minimax, client.producer, client.qwenimage,
      ];
      // @ts-expect-error Nano Banana requires a prompt.
      void client.nanobanana.generate({ action: 'generate' });
      // @ts-expect-error Reference action names remain a closed union.
      const invalid: AcemusicGenerateOptions = { action: 'unsupported' };
      void invalid;
    `;
    for (const kind of ['cts', 'mts']) {
      const consumer = join(temporary, `consumer.${kind}`);
      writeFileSync(consumer, consumerSource);
      execFileSync(process.execPath, [
        join(root, 'node_modules/typescript/bin/tsc'),
        '--noEmit', '--strict', '--skipLibCheck', '--target', 'ES2020', '--module', 'node16', consumer,
      ], { cwd: temporary, stdio: 'pipe' });
    }
  } finally {
    rmSync(temporary, { recursive: true, force: true });
  }
}, 60_000);
