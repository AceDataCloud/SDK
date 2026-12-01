import addOnUISdk from "https://express.adobe.com/static/add-on-sdk/sdk.js";
import { mountPanel } from "../shared/panel.js";
import "../shared/panel.css";
import { mountMediaImport } from "./media.js";
import { insertMedia } from "./insert-media.js";

const addToDesign = (item) => insertMedia(addOnUISdk.app.document, item);

await addOnUISdk.ready;
mountPanel(document.querySelector("#tasks"), addToDesign);
document.querySelector("#tasks [data-message=getToken]").href = document.querySelector("#media-application-link").href;
mountMediaImport(document.querySelector("#media"), addToDesign);

const button = document.querySelector("#add-sample");
const player = document.querySelector("#sample-player");
const status = document.querySelector("#sample-status");
button.addEventListener("click", async () => {
  button.disabled = true;
  try {
    await addToDesign({ title: "Studio chimes", url: player.src });
    status.textContent = "Sample added.";
  } catch {
    status.textContent = "Could not add the sample to this design.";
  } finally {
    button.disabled = false;
  }
});
