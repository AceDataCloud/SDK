import { build } from "esbuild";
import { copyFile, cp, mkdir } from "node:fs/promises";
for (const project of ["adobe", "adobe-gpt-image"]) {
  await mkdir(`dist/${project}`, { recursive: true });
  await build({entryPoints:[`${project}/app.js`], bundle:true,format:"esm",outfile:`dist/${project}/app.js`,
    external:["https://express.adobe.com/static/add-on-sdk/sdk.js", "https://new.express.adobe.com/static/add-on-sdk/sdk.js"],target:"es2022"});
  for (const name of ["index.html", "manifest.json"]) await copyFile(`${project}/${name}`, `dist/${project}/${name}`);
  await cp(`${project}/icons`, `dist/${project}/icons`, { recursive: true });
}
await copyFile("canva/studio-chimes.mp3", "dist/adobe/studio-chimes.mp3");
if (!process.argv.includes("--adobe-only")) {
  await build({entryPoints:["canva/app.js"],bundle:true,format:"iife",outfile:"dist/canva/app.js",
    target:"es2022",minify:true,define:{"process.env.NODE_ENV":'"production"'},
    plugins:[{name:"inline-canva-styles",setup(b){b.onLoad({filter:/\.css$/},async a=>{
      const { readFile }=await import("node:fs/promises");
      return {contents:"const s=document.createElement('style');s.textContent="+JSON.stringify(await readFile(a.path,"utf8"))+";document.head.append(s);",loader:"js"};
    });}}]});
  await copyFile("shared/messages.json", "dist/canva/messages_en.json");
}
