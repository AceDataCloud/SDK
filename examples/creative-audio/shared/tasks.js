export async function fetchTracks(token, taskId, send = fetch) {
  const id = taskId.trim();
  if (!id || !token.trim()) throw new Error("Enter an application token and an existing task ID.");
  const response = await send("https://api.acedata.cloud/acemusic/tasks", {
    method: "POST", redirect: "error", credentials: "omit",
    headers: { Authorization: "Bearer " + token.trim(), "Content-Type": "application/json" },
    body: JSON.stringify({ action: "retrieve", id }),
  });
  if (!response.ok) throw new Error("Task lookup returned HTTP " + response.status + ".");
  const result = await response.json();
  const group = result.response ?? {};
  if (result.id !== id || (group.task_id != null && group.task_id !== id)) {
    throw new Error("The returned task ID differs from the requested task.");
  }
  const tracks = Array.isArray(group.data) ? group.data.flatMap((item) => {
    if (!item || typeof item.audio_url !== "string") return [];
    let url;
    try { url = new URL(item.audio_url); } catch { return []; }
    if (url.protocol !== "https:" || url.username || url.password) return [];
    return [{ title: item.title || "ACE Music track", url: url.href,
              durationMs: Math.round(Number(item.duration) * 1000) }];
  }) : [];
  return {
    state: group.status || result.state || result.status || "pending",
    tracks,
    traceId: result.trace_id || group.trace_id,
  };
}

const assetTypes = new Set(["midi", "image", "video"]);

export async function listAssets(token, page = 1, send = fetch) {
  if (!token.trim()) throw new Error("An application token is required.");
  const response = await send("https://api.acedata.cloud/acemusic/assets", {
    method: "POST", redirect: "error", credentials: "omit",
    headers: { Authorization: "Bearer " + token.trim(), "Content-Type": "application/json" },
    body: JSON.stringify({ action: "retrieve", page, page_size: 20 }),
  });
  if (!response.ok) throw new Error("Asset lookup returned HTTP " + response.status + ".");
  const data = await response.json();
  if (!Array.isArray(data.items) || !Number.isInteger(data.count) || data.count < 0) {
    throw new Error("Invalid asset history.");
  }
  return {
    items: data.items.filter(asset => asset && typeof asset.id === "string" && asset.id &&
      asset.status === "available" && assetTypes.has(asset.type)),
    more: page * 20 < data.count,
  };
}

export async function generateTrack(token, prompt, send = fetch, asset = null) {
  if (!token.trim() || !prompt.trim()) throw new Error("Enter an application token and describe the soundtrack.");
  if (asset && (!asset.id || !assetTypes.has(asset.type) || asset.status !== "available")) {
    throw new Error("Select an available reference asset.");
  }
  const response = await send("https://api.acedata.cloud/acemusic/audios", {
    method: "POST", redirect: "error", credentials: "omit",
    headers: { Authorization: "Bearer " + token.trim(), "Content-Type": "application/json" },
    body: JSON.stringify({ action: "generate", custom: false, async: true, model: "acemusic-v1.1",
      prompt: prompt.trim(), ...(asset && { asset_id: asset.id, asset_type: asset.type }) }),
  });
  const result = await response.json();
  if (!response.ok || typeof result.task_id !== "string" || !result.task_id ||
      (result.success === false && result.status !== "submission_unknown")) {
    throw new Error("No confirmed task ID. Check your Ace task history before submitting again.");
  }
  return { id: result.task_id, state: result.status, traceId: result.trace_id ?? "—" };
}
