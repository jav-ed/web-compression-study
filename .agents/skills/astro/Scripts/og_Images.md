# Scripts/OG_Images

`src/Scripts/OG_Images/` holds the **OG (Open Graph) manifest builder** for the social-card pipeline. This folder produces a JSON manifest describing every page that needs a card: the title and subtitle text, the variant template, the theme tokens, and the font face paths. An external Bun renderer (not in this repo) consumes that manifest after build and produces the actual `.webp` files. How to run that renderer, its arguments, size limits and failures are in the `web-comp-tools` skill, on its Og_Image page.

The rules that hold on every stack (generated and never committed, one name rule, no borrowed card, the `<head>` tag, head tags, WebP, verify) are in the `web-comp-tools` skill, page "Per-page cards, what every site does"; this page holds only the Astro wiring.

This is the usage view: file map, output format, how to wire into a new project, what does NOT belong here, naming, and an add/rename checklist. Do not load the developer detail for normal use. Read [OG images pipeline internals](./Detail/og_Images_Pipeline.md) only when changing the integration or the worker, or debugging an empty or malformed manifest (which Astro hooks fire and in what order, how the virtual `/og_Manifest.json` route works, why manifest building and rendering are split, the manifest payload shape, how each role's font file is found).

This is the most isolated folder in `Scripts/`. Most projects can leave it alone once configured. Editable project inputs live in `src/Data/Og_Img/`; this folder should only contain the manifest machinery and validation.

## What lives here

```
OG_Images/
└── Og_Img_Gen/
    ├── manifest_Integration.js       # Astro integration. Injects the route + moves the manifest.
    ├── output_Config_Validation.js   # validates Data/Og_Img output paths and format.
    └── Manifest/
        ├── theme_Helper_Mn.js        # resolves theme tokens into the manifest payload
        ├── worker_Mn.js              # manifest route handler. Walks collections, returns JSON.
        └── Helpers/                  # route, font, asset, template, and payload helpers
```

The `_Mn` suffix on `Manifest/*` files marks them as manifest-internal modules: helpers consumed when building the manifest, not direct entry points.

`worker_Mn.js` is misleadingly named for historical reasons. It is the **manifest route handler**, not the image renderer. It exports a `GET()` function that Astro calls during build to produce the manifest JSON.

The project-owned inputs this machinery consumes (template catalogue, asset and icon registries, output format and paths, theme contract) live in `src/Data/Og_Img/`. [Data Og_Img](../Data/og_Img.md) describes each file and how to register a template, icon or asset role.

## Output format

The OG cards are **WebP**. The constant is `og_Img_Format = "webp"` in `src/Data/Og_Img/og_Output_Config.js`; the file extension constant `og_Img_Ext = "webp"` must stay in sync because the `<meta property="og:image">` URL builder consumes it.

Crawler compatibility for WebP is project-tested on LinkedIn, X, Mastodon and Facebook (141 cards: about 30 KB each against about 53 KB for JPEG). A failure on those platforms once turned out to be a minifier that dropped the `<head>` tag, not the format; the `web-comp-tools` skill ("Per-page cards, what every site does") has the rule. Retest LinkedIn, X and Mastodon after any format change.

`og_Img_Format` is passed to the external renderer via `manifest.meta.img_Format`, so the renderer encodes to whatever the constant says. The same value drives the `<meta property="og:image">` URL extension on the site side.

## Importing and wiring

The integration is wired in `astro.config.mjs`:

```js
// astro.config.mjs
import { generate_Og_Manifest } from "./src/Scripts/OG_Images/Og_Img_Gen/manifest_Integration.js";

export default defineConfig({
  integrations: [generate_Og_Manifest()],
});
```

Files inside `OG_Images/` import freely from each other, and may import:

- `Data/Og_Img/` — template defaults, assets, output format/paths, theme contract.
- `Utils/Common/` — language tables, locale detection.
- `Content_Schemas/` — for typing the manifest entries against collection schemas.
- `Multi_Lang_Txts/` — if OG titles/subtitles use translation tables.

They should NOT import from `Browser_Client/` (different runtime), pages, or components. The worker process has its own dependency tree — keep it lean and isolated.

## Fonts in OG images

OG cards reuse the site's font registry (`src/Data/Common/font_Config.js`) — there is no separate font ingestion. A role enters OG generation when both `og_Style` and `og_Subset` are set on its `font_Config` entry; roles without those fields are emitted to the page but skipped by the OG pipeline (the right design for a face only needed at runtime). For the resolution mechanics (how `Code/shared/font_Files.js` finds each role's file, a local path or the Astro font cache, and how the paths go into the manifest payload) see [OG images pipeline internals, Fonts in OG images](./Detail/og_Images_Pipeline.md). For the project-setup view of how font roles flow into every consumer (runtime, OG, Mermaid), see [`../Fonts/bootstrap.md`](../Fonts/bootstrap.md).

## What does NOT belong here

| Pattern | Where it goes |
|---|---|
| The `<meta property="og:image">` tag in HTML | A page or layout `.astro` file (for example `Layouts/Base_Layouts/Init_Layout.astro`) |
| Crawler-specific HTML tweaks (e.g. fallback `<img>` tags) | A layout file, not the generator |
| Static social cards (pre-rendered, checked into `public/`) | `public/og/`. Bypassing the pipeline is fine for one-off images. |
| Font registration | `src/Data/Common/font_Config.js`. The worker finds each role's file through `Code/shared/font_Files.js`; never add bare `.woff2` paths to the worker. |
| Local font files | `src/Assets/Fonts/<Family>/`. Registered via `fontProviders.local()` in `astro.config.mjs`. The worker reads them from this path directly, so they need no build and no cache. |
| Template defaults, output format/paths, reusable OG assets, theme tokens | `src/Data/Og_Img/`. Scripts validates and consumes them; Data owns them. |

## Naming

- The `_Mn` suffix on `Manifest/*` files is the convention indicating "manifest-internal helper". Use it for every helper in that folder.
- Other files follow improved_Camel_Snake: verb-first lowercase for actions (`manifest_Integration.js`), noun-first uppercase for feature modules.
- The handler name `worker_Mn.js` will inshallah be renamed to reflect its actual role once the external renderer's interface stabilises.

## Add or rename — checklist

1. **Touching the manifest shape**: edit the `GET()` handler in `worker_Mn.js` and the relevant helper in `Manifest/Helpers/`. The external renderer's expected schema is the contract; any payload change has to be coordinated with the renderer. For the current payload shape see [OG images pipeline internals, Manifest payload](./Detail/og_Images_Pipeline.md).
2. **Changing the output format** (WebP → JPEG, etc.): update both `og_Img_Format` and `og_Img_Ext` in `src/Data/Og_Img/og_Output_Config.js`. Then retest LinkedIn, X, Mastodon, and any other crawlers in scope, and write the result into the project's own OG docs.
3. **Renaming a file in `Manifest/`**: grep `manifest_Integration.js` (the entrypoint path is hard-coded in the `injectRoute` call). The external renderer does not import from this folder, so renames here are repo-internal.
4. **Adding or using a template, icon, asset role, legal image or image-led page**: these are project inputs, not machinery. Follow [Data Og_Img](../Data/og_Img.md) ("Template defaults and overrides", "Asset paths", and its checklist); missing icons and assets fail loudly by design.
5. **Verifying after changes**: run `astro build` and inspect `Cache/Og_Gen/og_Manifest.json` (the moved manifest, not `dist/og_Manifest.json` which is the pre-move location). Then run the renderer as the `web-comp-tools` skill describes (Og_Image page) and inspect `dist/Og_Gen/` for the produced `.webp` files.
