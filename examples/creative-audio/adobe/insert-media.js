export async function insertMedia(doc, { type = "audio", title, url }, send = fetch) {
  const file = await send(url, { credentials: "omit", referrerPolicy: "no-referrer" });
  if (!file.ok) throw new Error("Media download returned HTTP " + file.status + ".");
  const blob = await file.blob();
  if (!blob.size) throw new Error("The media download was empty.");
  if (type === "image") await doc.addImage(blob, { title });
  else if (type === "video") await doc.addVideo(blob, { title });
  else await doc.addAudio(blob, { title });
}
