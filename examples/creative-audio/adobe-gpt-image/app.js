import addOnUISdk from "https://new.express.adobe.com/static/add-on-sdk/sdk.js";
import "../shared/panel.css";
import { mountMediaImport } from "../adobe/media.js";
import { insertMedia } from "../adobe/insert-media.js";

await addOnUISdk.ready;
mountMediaImport(document.querySelector("#media"), (item) => insertMedia(addOnUISdk.app.document, item), "openai");
