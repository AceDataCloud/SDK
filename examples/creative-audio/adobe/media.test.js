import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import { fetchMedia } from "./media.js";
import { insertMedia } from "./insert-media.js";

const id = "original-task";
const url = "https://example.test/gpt-image.png";
const saved = {
  id,
  request: { model: "gpt-image-2.6" },
  finished_at: 1700000000,
  response: { success: true, task_id: id, data: [{ url }] },
};

test("reads the original GPT Image task and inserts one image with the Adobe document API", async () => {
  const found = await fetchMedia("openai", "fixture", id, async (endpoint, request) => {
    assert.equal(endpoint, "https://api.acedata.cloud/openai/tasks");
    assert.equal(request.headers.Authorization, "Bearer fixture");
    assert.deepEqual(JSON.parse(request.body), { action: "retrieve", id });
    return Response.json(saved);
  });
  assert.deepEqual(found, { state: "completed", items: [{ type: "image", title: "GPT Image 1", url }] });
  const bytes = new Uint8Array(await readFile(new URL("../adobe-gpt-image/icons/gpt-image.png", import.meta.url)));
  let inserted = 0;
  const doc = { async addImage(blob, attributes) {
    assert.ok(blob instanceof Blob);
    assert.equal(blob.type, "image/png");
    assert.deepEqual(new Uint8Array(await blob.arrayBuffer()), bytes);
    assert.deepEqual(attributes, { title: "GPT Image 1" });
    inserted++;
  } };
  await insertMedia(doc, found.items[0], async (endpoint, request) => {
    assert.equal(endpoint, url);
    assert.deepEqual(request, { credentials: "omit", referrerPolicy: "no-referrer" });
    return new Response(bytes, { headers: { "Content-Type": "image/png" } });
  });
  assert.equal(inserted, 1);
});

test("rejects shared OpenAI tasks outside GPT Image and a mismatched original ID", async () => {
  await assert.rejects(fetchMedia("openai", "fixture", id, async () =>
    Response.json({ ...saved, request: { model: "gpt-4.1" } })), /does not identify a GPT Image model/);
  await assert.rejects(fetchMedia("openai", "fixture", id, async () =>
    Response.json({ ...saved, response: { ...saved.response, task_id: "different" } })), /ID differs/);
});

test("keeps unfinished and failed outputs out of the media picker", async () => {
  const pending = { ...saved, finished_at: null, response: { ...saved.response, status: "pending" } };
  const failed = { ...saved, response: { ...saved.response, success: false } };
  assert.deepEqual(await fetchMedia("openai", "fixture", id, async () => Response.json(pending)),
    { state: "pending", items: [] });
  assert.deepEqual(await fetchMedia("openai", "fixture", id, async () => Response.json(failed)),
    { state: "failed", items: [] });
});

test("keeps finished items from a partial task and excludes its unfinished items", async () => {
  const response = { ...saved.response, success: false, status: "partial_failed", data: [
    { url, state: "succeeded" }, { url: "https://example.test/preview.png", state: "pending" },
  ] };
  assert.deepEqual(await fetchMedia("openai", "fixture", id, async () => Response.json({ ...saved, response })),
    { state: "partial_failed", items: [{ type: "image", title: "GPT Image 1", url }] });
});
