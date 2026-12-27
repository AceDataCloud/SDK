import { fetchTracks, generateTrack, listAssets } from "./tasks.js";
import messages from "./messages.json";

function english(id, values = {}) {
  return messages[id].defaultMessage.replace(/\{(\w+)\}/g, (_, key) => String(values[key]));
}

function bindFormAction(form, run) {
  const activate = (event) => {
    event.preventDefault();
    if (form.reportValidity()) run();
  };
  // Express blocks native form submission in its iframe before the submit event fires.
  form.querySelector('button[type="submit"]').addEventListener("click", activate);
  form.addEventListener("submit", activate);
}

export function mountPanel(root, insertTrack, translate = english, openLink) {
  root.innerHTML = `<form><label><span data-message="appToken"></span><input type="password" autocomplete="off" required></label>
    <label><span data-message="taskId"></span><input type="text" required></label>
    <button type="submit" data-message="find"></button></form>
    <details><summary data-message="create"></summary><form><label><span data-message="prompt"></span><textarea required></textarea></label>
    <label><span data-message="reference"></span><select name="asset"><option value="" data-message="noReference"></option></select></label>
    <button type="button" data-load-assets data-message="loadAssets"></button>
    <p data-message="cost"></p><button type="submit" data-message="generate"></button></form></details>
    <p aria-live="polite"></p><section></section>
    <a data-message="getToken" href="https://platform.acedata.cloud/console/applications" target="_blank" rel="noopener noreferrer"></a>`;
  for (const element of root.querySelectorAll("[data-message]")) {
    element.textContent = translate(element.dataset.message);
  }
  if (openLink) root.querySelector("a").onclick = (event) => {
    event.preventDefault();
    openLink(event.currentTarget.href);
  };
  const form = root.querySelector("form");
  const [token, task] = form.querySelectorAll("input");
  const status = root.querySelector("[aria-live]");
  const results = root.querySelector("section");
  const generation = root.querySelector("details form");
  const generateButton = generation.querySelector('button[type="submit"]');
  const selector = generation.elements.asset;
  const loadButton = generation.querySelector("[data-load-assets]");
  const owned = new Map();
  let nextPage = 1;
  let revision = 0;
  token.addEventListener("input", () => {
    revision++;
    nextPage = 1;
    owned.clear();
    selector.length = 1;
    loadButton.disabled = false;
    loadButton.hidden = false;
    loadButton.textContent = translate("loadAssets");
    status.textContent = "";
  });
  loadButton.onclick = async () => {
    if (!token.value.trim()) { status.textContent = translate("tokenRequired"); return; }
    const original = revision;
    loadButton.disabled = true;
    try {
      const {items, more} = await listAssets(token.value, nextPage);
      if (revision !== original) return;
      for (const asset of items) {
        if (owned.has(asset.id)) continue;
        owned.set(asset.id, asset);
        selector.add(new Option((asset.name || asset.id) + " · " + asset.type, asset.id));
      }
      nextPage++;
      loadButton.hidden = !more;
      loadButton.textContent = translate("moreAssets");
      status.textContent = translate("assetCount", {count: owned.size});
    } catch {
      if (revision === original) status.textContent = translate("assetLookupFailed");
    } finally {
      if (revision === original) loadButton.disabled = false;
    }
  };
  bindFormAction(generation, async () => {
    if (generateButton.disabled) return;
    const prompt = generation.querySelector("textarea").value.trim();
    if (!token.value.trim()) { status.textContent = translate("tokenRequired"); return; }
    const asset = owned.get(selector.value) || null;
    generateButton.disabled = true;
    try {
      const { id, state, traceId } = await generateTrack(token.value, prompt, fetch, asset);
      task.value = id;
      root.querySelector("details").open = false;
      status.textContent = state === "submission_unknown"
        ? translate("submissionUnknown", { id, traceId })
        : translate("accepted");
    } catch {
      status.textContent = translate("uncertain");
    } finally { generateButton.disabled = false; }
  });
  let requestNumber = 0;
  bindFormAction(form, async () => {
    const request = ++requestNumber;
    results.replaceChildren();
    status.textContent = translate("searching");
    try {
      const id = task.value.trim();
      const { state, tracks, traceId } = await fetchTracks(token.value, id);
      if (request !== requestNumber) return;
      status.textContent = state === "submission_unknown"
        ? translate("submissionUnknown", { id, traceId: traceId ?? "—" })
        : translate("results", {state, count: tracks.length});
      for (const track of tracks) {
        const card = document.createElement("article");
        const title = document.createElement("strong");
        title.textContent = track.title;
        const player = document.createElement("audio");
        player.controls = true; player.preload = "none"; player.src = track.url;
        const button = document.createElement("button");
        button.textContent = translate("insert");
        button.onclick = async () => {
          button.disabled = true;
          try { await insertTrack(track); if (request === requestNumber) status.textContent = translate("inserted"); }
          catch (error) { if (request === requestNumber) status.textContent = translate(error.message === "unsupported" || error.message === "durationMissing" ? error.message : "insertFailed"); }
          finally { button.disabled = false; }
        };
        card.append(title, player, button); results.append(card);
      }
    } catch (error) {
      if (request === requestNumber) status.textContent = translate("lookupFailed");
    }
  });
}
