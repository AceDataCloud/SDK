import test from "node:test";
import assert from "node:assert/strict";
import { fetchTracks } from "./tasks.js";
test("retrieves only the existing task and preserves partial results",async()=>{
 const result=await fetchTracks("example","abc",async(url,request)=>{
   assert.equal(url,"https://api.acedata.cloud/acemusic/tasks");
   assert.deepEqual(JSON.parse(request.body),{action:"retrieve",id:"abc"});
   return Response.json({id:"abc",response:{task_id:"abc",status:"partial_failed",data:[{title:"Track",audio_url:"https://example.com/song.mp3",duration:2}]}});
 });
 assert.equal(result.state,"partial_failed");assert.equal(result.tracks[0].durationMs,2000);
});
test("rejects a task identity mismatch",async()=>{
 await assert.rejects(fetchTracks("example","abc",async()=>Response.json({id:"def"})),/ID differs/);
});
test("generation sends no retry key and preserves an uncertain receipt", async () => {
  const { generateTrack } = await import("./tasks.js");
  const receipt = await generateTrack("example", " Jazz ", async (url, request) => {
    assert.equal(url, "https://api.acedata.cloud/acemusic/audios");
    const body = JSON.parse(request.body);
    assert.equal(body.prompt, "Jazz");
    assert.equal(request.headers["Idempotency-Key"], undefined);
    assert.equal(body.idempotency_key, undefined);
    assert.equal(body.async, true);
    return Response.json({ task_id: "owned", trace_id: "trace", status: "submission_unknown", success: false }, { status: 202 });
  });
  assert.deepEqual(receipt, { id: "owned", traceId: "trace", state: "submission_unknown" });
});
test("asset browsing is free and the selected ID and type reach the idea generator", async () => {
  const {listAssets, generateTrack} = await import("./tasks.js");
  const asset = {id:"asset", type:"midi", name:"Theme",status:"available"};
  const result = await listAssets("token", 2, async (url, request) => {
    assert.equal(url, "https://api.acedata.cloud/acemusic/assets");
    assert.deepEqual(JSON.parse(request.body),{action:"retrieve",page:2,page_size:20});
    return Response.json({items:[asset,{...asset,status:"expired"}],count:45});
  });
  assert.deepEqual(result, {items:[asset], more:true});
  await generateTrack("token","folk", async (_url, request) => {
    const body = JSON.parse(request.body);
    assert.deepEqual([body.asset_id,body.asset_type],["asset","midi"]);
    return Response.json({task_id:"song"});
  },asset);
});
