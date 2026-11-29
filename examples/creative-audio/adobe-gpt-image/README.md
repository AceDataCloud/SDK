# GPT Image Import for Adobe Express

Select a finished image from an existing GPT Image task you own and add it to the current Express design. The task must retain its GPT Image model in the saved request. Lookup checks the same task ID and shows finished images only. The add-on asks for an Ace Data Cloud service key, keeps it in the current panel input, and downloads the selected image without credentials.

Run `npm ci`, `npm test` and `npm run build -- --adobe-only` from `examples/creative-audio`. The standalone Adobe package contents are in `dist/adobe-gpt-image/`. ZIP the contents with `manifest.json` at the archive root. The package uses the Express UI SDK's `app.document.addImage(Blob, attributes)` method.

The product artwork is packaged at `icons/gpt-image.png` in the required 144×144 listing size. [Product artwork source](https://github.com/AceDataCloud/GPTImageDify/blob/6916f7f1ee7fdb9531abf1c3ef1c57a34061eaf7/_assets/icon.png) · [Adobe Express SDK contract](https://developer.adobe.com/express/add-ons/docs/references/addonsdk/app-document/)

An authorized Adobe publisher can enable Add-on Development for a real editor test and use the in-app distribution workflow to create or locate this independent listing. Capture the required listing screenshot from the actual Express host after verifying installation and image insertion. The package imports already-generated outputs and exposes no generation controls. Describe that scope on the review form and follow Adobe's disclosure guidance. [Public distribution](https://developer.adobe.com/express/add-ons/docs/guides/build/distribute/public-dist/) · [Adobe generative-AI requirements](https://developer.adobe.com/express/add-ons/docs/guides/build/distribute/guidelines/genai/requirements/)
