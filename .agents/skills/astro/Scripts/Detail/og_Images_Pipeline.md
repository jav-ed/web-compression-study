# OG Images pipeline — deep dive

Developer background, not needed for normal use: read it when you change this machinery or debug it. Ordinary use is on [OG_Images (usage)](../og_Images.md).

How the in-repo manifest builder actually executes during `astro build`: which Astro hooks fire and in what order, how the virtual `/og_Manifest.json` route gets injected and walked, what the manifest payload looks like on the way to the external renderer, and how each role's font file is found. Use this when modifying `manifest_Integration.js` / `worker_Mn.js`, adding a new field to the manifest payload, debugging a build that emits an empty or malformed manifest, or porting the pipeline to a new project. For the author-facing usage (file map, output format policy, wiring into `astro.config.mjs`, what NOT to put here, rename checklist) see [og_Images.md](../og_Images.md).

## How the pipeline works

1. **`astro:config:setup` fires.** `manifest_Integration.js` calls `injectRoute({ pattern: "/og_Manifest.json", entrypoint: ".../worker_Mn.js" })`, adding a virtual route to the build. The route does not exist as a file in `src/pages/`; the integration synthesises it at config time.
2. **`astro build` runs.** Astro renders every page including the injected virtual route. `worker_Mn.js`'s `GET()` handler walks every content collection, resolves each entry's OG spec (resolved template + theme + asset roles + icon choices + font paths + per-collection defaults from `Data/Og_Img/og_Image_Config.ts`), and returns the manifest JSON. Astro writes it to `dist/og_Manifest.json`.
3. **`astro:build:done` fires.** The integration moves `dist/og_Manifest.json` to `Cache/Og_Gen/og_Manifest.json`. The path comes from `Data/Og_Img/og_Output_Config.js` (`rel_Path_Json`). The move is a rename, not a copy — `dist/og_Manifest.json` no longer exists after this step.
4. **External Bun renderer runs.** Out-of-repo. Reads `Cache/Og_Gen/og_Manifest.json`, renders one `.webp` per task, writes to `dist/Og_Gen/`. The cards are never committed; the `web-comp-tools` skill explains why. Invocation is project-CI's responsibility; this repo does not ship the renderer. How to run it and what fails: the `web-comp-tools` skill.
5. **Crawlers fetch them.** The deployed site's `<meta property="og:image">` tags point at `Og_Gen/<page>.webp`.

The split between manifest building (Astro integration, full access to `astro:content`) and image rendering (heavy Takumi layout and raster output in an external Bun tool) is deliberate. The manifest builder needs project schemas, font registries, theme tokens; the renderer needs none of that — it just consumes JSON and writes bytes.

## Fonts in OG images

The manifest builder reads font roles from `src/Data/Common/font_Config.js`, the same registry the rendered site uses. There is no separate font ingestion for OG cards.

Two derived exports drive the link:

- `og_Font_Roles`: filtered subset of configured roles where both `og_Style` and `og_Subset` are set. Each role in this list becomes a font face the external renderer can call by name.
- `primary_Font`: the `primary` role. OG card templates use this face for body text by default; `worker_Mn.js` writes `meta.font_Display = primary_Font.family_Name` into the manifest payload.

A role enters OG generation by having both fields populated:

```js
primary: {
  family_Name: "Platypi",
  weights:     ["100 900"],
  // ...
  og_Style:    "normal",      // or "italic"
  og_Subset:   "latin",       // or "latin-ext", "cyrillic", etc.
}
```

A role without `og_Style` and `og_Subset` is registered with Astro Fonts API and emitted to the page, but `og_Font_Roles` skips it. That is the right design for a face only needed at runtime (a script-specific font like Quran, an icon font, a dev-only switcher candidate).

`worker_Mn.js` gets each role's font file from `build_Og_Font_Variants` in `Helpers/font_Context_Mn.js`, which calls `find_Role_Font_File` in `Code/shared/font_Files.js` (the Mermaid measuring uses the same function). A role with `provider: "local"` is read from the `variants[].src` path in `font_Config.js`, so it needs no build and no cache. Any other role is found in Astro's font cache `node_modules/.astro/fonts/`: Astro 7 names cached files by content hash, so the lookup opens each cached `.woff2` with fontkit, keeps the files whose family and style match the role (and, for a static font, whose weight matches), and requires exactly one. No match asks for a build; several matches mean leftovers (Astro never prunes the cache, and the subsets of one family look alike), and the error says to delete the folder and build again. The resolved paths are written into the manifest payload as `fonts.<role>.variants[].src` entries (`./` plus a project-root-relative path), and the external renderer reads files directly from those paths.

For the project-setup view of how font roles flow into every consumer (runtime, OG, Mermaid), see [`../Fonts/bootstrap.md`](../../Fonts/bootstrap.md).

## Manifest payload — what the renderer consumes

The JSON written to `Cache/Og_Gen/og_Manifest.json` has two top-level keys:

- `meta` — globally-derived values the renderer needs once: `img_Format` (from `og_Img_Format` in `Data/Og_Img/og_Output_Config.js`), `font_Display` (the `primary_Font.family_Name`), font file paths under `fonts.<role>.variants[]`, and theme tokens resolved by `theme_Helper_Mn.js`.
- `tasks` — one entry per page that wants a card. Each task carries the resolved template name, per-page text (title + subtitle, resolved via `Multi_Lang_Txts` + collection frontmatter), the output filename (under `dist/Og_Gen/`), and any per-collection defaults pulled from `Data/Og_Img/og_Image_Config.ts`.

For `zet_General_Split_Icon`, the manifest must contain exactly one icon source: `variant_Data.general_Icon_Kind` for built-ins or `asset_Roles.general_Icon` for a project-owned SVG. `og_Icon_Config.ts` is the project-owned source of that choice. The builder and external renderer both hard-fail when the icon is missing or ambiguous.

Any change to this shape is a contract change with the external renderer. The renderer's expected schema lives outside this repo; coordinate before adding or removing fields. The renderer's manifest contract is documented with the renderer; the `web-comp-tools` skill names where.
