import { Acemusic } from '../src/resources/providers/acemusic';
import { TaskHandle, taskStatus } from '../src/runtime/tasks';
import { Transport } from '../src/runtime/transport';

describe('ACE Music', () => {
  it('submits once without the retired header', async () => {
    const request = jest.fn().mockResolvedValue({task_id:'original'});
    const provider = new Acemusic({request} as any);
    const task = await provider.generate({prompt:'folk'});
    expect(task).toBeInstanceOf(TaskHandle);
    expect(task.id).toBe('original');
    expect(request).toHaveBeenCalledWith('POST','/acemusic/audios',{
      json:{action:'generate',prompt:'folk',async:true},
    });
  });
  it('returns a handle for imports and synchronous data for asset reads', async () => {
    const request = jest.fn().mockResolvedValueOnce({task_id:'job'}).mockResolvedValueOnce({data:{id:'asset'}}).mockResolvedValueOnce({items:[],count:0}).mockResolvedValueOnce({task_id:'song'});
    const provider = new Acemusic({request} as any);
    expect((await provider.uploadAsset({type:'midi',url:'https://example.com/song.mid'})).id).toBe('job');
    expect(await provider.getAsset({id:'asset'})).toEqual({data:{id:'asset'}});
    expect(await provider.listAssets({type:'image',page:2,pageSize:10})).toEqual({items:[],count:0});
    await provider.generate({assetId:'asset',assetType:'midi',prompt:'theme'});
    expect(request.mock.calls.map((call) => call[2])).toEqual([
      {json:{action:'upload',type:'midi',url:'https://example.com/song.mid',async:true}},
      {json:{action:'retrieve',id:'asset'}},
      {json:{action:'retrieve',type:'image',page:2,page_size:10}},
      {json:{action:'generate',asset_type:'midi',asset_id:'asset',prompt:'theme',async:true}},
    ]);
  });
  it('keeps processing groups pending and treats partial failure as terminal', () => {
    const response={data:[{state:'succeeded',audio_url:'https://cdn.acedata.cloud/one.mp3'}]};
    expect(taskStatus({state:'processing',response})).toBe('');
    expect(taskStatus({state:'partial_failed',response})).toBe('failed');
  });
  it.each([true, false])('stops waiting on submission_unknown (in receipt: %s)', async (submitted) => {
    const receipt = { task_id: 'original', trace_id: 'trace', status: 'submission_unknown', error: { code: 'submission_unknown' } };
    const lookup = { id: 'original', state: 'processing', response: receipt };
    const request = jest.fn().mockResolvedValueOnce(submitted ? receipt : { task_id: 'original' }).mockResolvedValueOnce(lookup);
    const handle = await new Acemusic({ request } as any).generate({ prompt: 'folk' });
    const result = await handle.wait({ maxWait: 100, pollInterval: 0 });
    expect(result).toEqual(submitted ? { response: receipt } : lookup);
    expect(taskStatus(result)).toBe('submission_unknown');
    expect(handle.done).toBe(true);
    expect(request).toHaveBeenCalledTimes(submitted ? 1 : 2);
  });
  it('does not retry a lost paid submission', async () => {
    const previous=global.fetch;
    const mock=jest.fn().mockRejectedValue(new Error('lost response'));
    global.fetch=mock as any;
    try {
      const transport=new Transport({apiToken:'token',maxRetries:2});
      await expect(transport.request('POST','/acemusic/audios',{json:{prompt:'folk'}})).rejects.toThrow();
      expect(mock).toHaveBeenCalledTimes(1);
    } finally { global.fetch=previous; }
  });
  it('passes task filters without mixing pagination shapes', async () => {
    const request = jest.fn().mockResolvedValue({items:[],count:0});
    const provider = new Acemusic({request} as any);
    await provider.tasks({action:'list',type:'audios',limit:10,offset:20,createdAtMin:100,createdAtMax:200});
    expect(request).toHaveBeenLastCalledWith('POST','/acemusic/tasks',{json:{
      action:'list',type:'audios',limit:10,offset:20,created_at_min:100,created_at_max:200,
    }});
    await provider.tasks({action:'list',page:2,pageSize:5});
    expect(request).toHaveBeenLastCalledWith('POST','/acemusic/tasks',{json:{action:'list',page:2,page_size:5}});
  });

  it.each([
    [{action:'upload',audioUrl:'https://example.com/reference.mp3'}, {action:'upload',audio_url:'https://example.com/reference.mp3',async:true}],
    [{action:'cover',audioId:'track-a',lyric:'Verse',style:'Folk'}, {action:'cover',audio_id:'track-a',lyric:'Verse',style:'Folk',async:true}],
    [{action:'mashup',mashupAudioIds:['a','b','c'],styleInfluence:47,lyric:'Verse',style:'Folk',audioInfluence:80}, {action:'mashup',mashup_audio_ids:['a','b','c'],style_influence:47,lyric:'Verse',style:'Folk',audio_influence:80,async:true}],
  ])('does not inject defaults from other actions', async (options, expected) => {
    const request = jest.fn().mockResolvedValue({task_id:'original'});
    const provider = new Acemusic({request} as any);
    await provider.generate(options as any);
    expect(request.mock.calls[0][2].json).toEqual(expected);
  });

});
