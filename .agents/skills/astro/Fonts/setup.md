# Fonts

Astro projects in this org load fonts through Astro's Fonts API exclusively. The API is configured in `astro.config.mjs` under the top-level `fonts: [...]` array, and consumed in `<head>` via `<Font cssVariable="..." preload={...} />` (imported from `astro:assets`). The API handles fetching, subsetting, self-hosting, and `<link rel="preload">` emission. No manual `<link rel="stylesheet">` to Google/jsDelivr CSS, no inline `@import url(...)`, and (with one exception, see below) no hand-written `@font-face`.

Reference implementations are listed in [Reference projects](../reference_Projects.md): one `astro.config.mjs` uses both providers in one config (the gold standard); the others are Fontsource-only.

## No Google Fonts, ever

Never `fontProviders.google()`. Never `<link href="https://fonts.googleapis.com/...">`. Never `@import url("https://fonts.googleapis.com/...")` or `https://fonts.gstatic.com/...`. Every typeface request to Google's CDN sends the visiting IP address to Google, which under EU/GDPR is an unlawful transfer of personal data to a third party without explicit consent — German courts have ruled individual sites liable for this. The rule is absolute: not in production, not in dev, not in a fallback. Fontsource ships the same open-source faces (Public Sans, Spectral, Lora, Crimson Pro, IBM Plex, Geist, Jakarta Sans, Maple Mono, Instrument Sans, Newsreader, etc.) packaged for self-hosting; it is the only third-party provider this org uses.

Also forbidden: any runtime font loader that fetches a font file from an external URL when a real user loads the page, regardless of which URL. If you find yourself reaching for a Google Fonts URL, find the matching `@fontsource/<family>` package instead. If the face is not on Fontsource, ship it as a local font (next section), but only with a licence that allows redistribution on a website; without one, get permission or pick another face, and write down any decision to ship meanwhile.

The rule concerns Google's servers, not where an open font file was first published. Many Fontsource faces come from the open-source `google/fonts` repository under the SIL Open Font License; that is fine, because the file is then served from our own domain. What matters is that every shipped font has its source and licence on record and that nothing in `dist/` points at a font host. Keep that record and run the host check from [Sources and licences](sources_And_Licences.md).

## Two providers, one API

Both are imported from `astro/config`:

```js
import { defineConfig, fontProviders } from "astro/config";
```

Astro 7.4 lists eight providers (`adobe`, `bunny`, `fontshare`, `fontsource`, `google`, `googleicons`, `local`, `npm`). This org uses `fontsource` and `local` only; `google` and `googleicons` are forbidden by the rule above.

### 1. `fontProviders.fontsource()` — for open-source faces

For any face on the Fontsource registry. At build time Astro downloads the face from Fontsource's API and the jsDelivr CDN (`cdn.jsdelivr.net/fontsource/fonts/<id>:vf@latest/...`), subsets it, caches it in `node_modules/.astro/fonts/`, and emits self-hosted files into `dist/_astro/fonts/`. Visitors never hit a third-party server; only the build machine does. The download follows `@latest` and ignores the Fontsource version in your `package.json`, so a new Astro release can change which file you receive.

```js
fonts: [
  {
    provider: fontProviders.fontsource(),
    name: "Public Sans",
    cssVariable: "--astro_Fnt_Public_Sans",
    weights: ["100 900"],  // variable font — one file, full weight range
  },
]
```

If the face is a **variable font** (most modern Fontsource faces are), use a weight range string `"100 900"` — Astro downloads one file covering the full weight range instead of separate static files per weight. For non-variable fonts, list individual weights: `weights: [400, 600, 700]`.

**Extra variable axes.** A family with axes beyond weight (optical size `opsz`, width `wdth`) is served, since Astro 7.4 (unifont 1.0), as the file with all registered axes. For two such families that was about 100 KB more per first visit, and browsers then apply optical sizing on their own, which changes headline shapes and any OG cards drawn with the same file. The Fontsource provider has no option to choose axes (`variableAxis` belongs to the Google provider, which is forbidden). Check what you actually receive by reading `variationAxes` with fontkit (see [Sources and licences](sources_And_Licences.md)); if you need weight-only, use local files.

### 2. `fontProviders.local()` — for files shipped under `src/Assets/Fonts/`

For faces Fontsource does not carry (licensed commercial fonts, in-house custom faces, niche scripts), and for a Fontsource face where you need one specific file, such as the weight-only Latin variable file of a family that the provider now serves with extra axes. Drop the `.woff2` files under `src/Assets/Fonts/<Family>/` (see [`../Assets/assets.md`](../Assets/assets.md) for the folder convention) and register each variant explicitly. The `local()` provider supersedes hand-written `@font-face` — never `@font-face` a local file directly when this provider is available. Local fonts still run through Astro's pipeline (hashed file names, generated `@font-face`, size-matched fallback fonts, preload); only the download step is yours, so the source and licence are yours to record.

```js
fonts: [
  {
    provider: fontProviders.local(),
    name: "Fnt_Al_Qalam_Quran_Regular",
    cssVariable: "--astro_Fnt_Al_Qalam_Quran_Regular",
    options: {
      variants: [
        {
          weight: "400",
          style: "normal",
          src: ["./src/Assets/Fonts/Quran/Al_Qalam_Quran_Regular.woff2"],
          display: "swap",
        },
      ],
    },
  },
]
```

Each variant in `variants[]` becomes one emitted face. Add more entries for italic/bold/etc. — there is no `weights: []` shortcut for local fonts; the API needs the file path per variant. For a variable file, give the weight range as the variant weight (`weight: "200 800"`); add `unicodeRange` to keep a Latin-only file from claiming other scripts.

**Getting the file: once, by hand, then commit it.** Astro never downloads a local font; the file in `src/Assets/Fonts/` is the source, and nothing updates it afterwards. Fetch it a single time, as WOFF2, with the skill's helper [`fetch_Font.ts`](../Code/fetch_Font.ts), run from the project root:

```bash
bun .agents/skills/astro/Code/fetch_Font.ts fontsource newsreader --version 5.3.0 \
  --out src/Assets/Fonts/Newsreader --name Newsreader_Variable_Latin
```

It downloads that exact package version from jsDelivr, checks the WOFF2 signature, writes the licence text beside the file, and prints the SHA-256, copyright, upstream, variable axes and a row for the font record. `--axis wght` (the default) is the weight-only file and `--axis standard` the all-axes file (Newsreader Latin: 58 KB against 132 KB); `--static --weight 400` takes a non-variable package; `--version latest` resolves and prints the version to record. A face that exists only as TTF or OTF (a vendor download) goes through `fetch_Font.ts convert <file> --out <dir> --name <File_Name>`, which runs `woff2_compress` and refuses any other input; converting is a modification, so read the licence first. Ship WOFF2 only. To change a file later, rerun with `--force` and the new version, update the font record, and clear `node_modules/.astro/fonts`.

Real-world example: the `astro.config.mjs` of the font reference project configures three Fontsource families (Maple Mono, Instrument Sans, Newsreader) plus one local family (`Fnt_Al_Qalam_Quran_Regular`) in the same `fonts: [...]` array — the providers compose freely.

## `cssVariable` naming convention

Every entry must declare a `cssVariable`. The org-wide convention is:

```
--astro_Fnt_<Family_Name>
```

- Prefix `astro_Fnt_` makes it obvious in DevTools that the var is owned by Astro's Fonts API and not a Tailwind-defined token.
- Family name in `PascalCase_Underscored` (e.g. `Public_Sans`, `Maple_Mono`, `Al_Qalam_Quran_Regular`) to match the project-wide `improved_Camel_Snake` convention.

The variable surfaces in CSS as `var(--astro_Fnt_Public_Sans)`. Tailwind picks it up through `@theme` in the entry stylesheet:

```css
@theme {
  --font-sans: var(--astro_Fnt_Public_Sans), system-ui, sans-serif;
}
```

After that, `font-sans` works as a standard Tailwind utility. Same pattern for `--font-serif`, `--font-mono`, etc.

## Variable chain and semantic tokens

The CSS side (Astro variable, bridge variable, Tailwind token, semantic token, and which to reference in components) is in [variable_Chain.md](variable_Chain.md).

## Runtime font swap

A reader-facing font switcher (the Aa panel of the `astro-blog` skill) is the canonical example of why a project plans for the four-layer chain up front: retrofitting the bridge layer is harder than adding it before the panel ships. The summary: **the script writes `--font-primary` as an inline style on `article.prose`; the CSS cascade does the rest, no `<head>` injection needed**. The panel's full design is in the `astro-blog` skill.

## Preloading — what to preload, what to skip

`<Font />` belongs in **one place**: the `<head>` of the root layout (typically `src/layouts/Layout.astro`). Every page renders through that layout, so a single `<Font />` declaration there covers the whole site; never repeat it per-page or per-component. If a project has more than one top-level layout, each one needs its own `<Font />` block — but most projects just have the one.

Configuration in `astro.config.mjs` decides which weights/styles are *fetched* (and emitted into `dist/`). Preload in `<Font preload={...} />` is a separate question: which of those should the browser **block the first paint on** by emitting `<link rel="preload">`.

Rule: preload only the LCP-critical variants. Everything else stays available (fetched lazily on first use) but does not bloat the initial preload payload.

```astro
<Font
  cssVariable="--astro_Fnt_Public_Sans"
  preload={[
    { weight: 400, style: "normal" },
    { weight: 700, style: "normal" },
  ]}
/>
```

In that project's `Layout.astro`, weight `400` is preloaded for body copy and weight `700` for the H1 — those two are guaranteed to render above the fold. Weights `500` and `600` are configured but not preloaded; they fetch on first use after paint.

For a single-weight font, `preload` may be a plain `true`:

```astro
<Font cssVariable="--astro_Fnt_Quran" preload />
```

For a local font with one variant, preload the one variant.

**Scope a role to the pages that show it.** A `<Font>` with `preload` makes every page download that file. A role that only some pages use, such as an Urdu face (about 240 KB) that only Urdu documents show, or a Quran face that only a few pages use, should render its `<Font>` only on those pages. In a role-driven layout, filter the configured roles per page before the `.map(...)`, and check the result with a per-page count of `rel="preload"` links in `dist/`.

**A face that only an opt-in control uses is declared without a preload.** The reader settings' extra faces (an easy-to-read Latin face, a second Arabic-script face) are picked by few readers. Give such a role `preload: false` and a marker field in the registry (for example `reader_Script`, naming the script it serves); the layout then emits its `<Font>` only on pages that mount the control and only for the page's script, and every consumer that must not show it (error pages, OG cards) skips each role with the marker. A declared face costs a few hundred bytes of CSS, not its file: the browser fetches it when text first uses it, which the control arranges when the reader shows interest (see the `astro-blog` skill, reader settings for non-Latin scripts).

## Weights gotcha — Astro defaults to `["400"]`

If you omit `weights` on a Fontsource entry, the API silently fetches only the 400 weight. Any `font-medium` (500), `font-semibold` (600), or `font-bold` (700) usage in markup then falls back to the system stack — no error, no warning, just unbranded text.

For **variable fonts**, use a range string to get the whole weight range in one file:

```js
weights: ["100 900"]
```

For **non-variable fonts**, list every weight the template uses:

```js
weights: [400, 600, 700]
```

To find which weights a template uses:

```bash
grep -rno "font-\(thin\|extralight\|light\|normal\|medium\|semibold\|bold\|extrabold\|black\)" src/
```

For local fonts, the equivalent miss is forgetting to add a `variants[]` entry for an italic or weight — but here at least the missing file will be obvious in DevTools (the face just doesn't render).

## Adding a new font — checklist

1. **Is it on Fontsource?** Search `https://fontsource.org/fonts` or check `npm view @fontsource/<family>`. If yes and weight-only (or all-axes) files are acceptable → use `fontProviders.fontsource()`. If it has extra axes you do not want, or Fontsource does not carry it → option 2.
2. **Local file?** Confirm the licence permits redistribution on a website (open licences such as the SIL OFL do; an end-user licence that forbids distribution or modification does not), get the file once as WOFF2 with `fetch_Font.ts` (see "Getting the file" above) into `src/Assets/Fonts/<Family>/` with the licence text beside it, and use `fontProviders.local()` with one `variants[]` entry per weight/style.
3. **Record the source.** Package or URL, version, licence and file hash go into the project's font record: [Sources and licences](sources_And_Licences.md).
4. **`cssVariable`** in the form `--astro_Fnt_<Family_Name>` (PascalCase_Underscored).
5. **Weights:** if the face is a variable font, use `weights: ["100 900"]` for the full weight range in one file. If non-variable, list every weight the template uses. Default `["400"]` is rarely enough.
6. **Wire to Tailwind** by adding the var to a `@theme { --font-* }` token in the entry stylesheet.
7. **Preload** only the LCP-critical variants from `Layout.astro` (or wherever `<head>` lives), and only on the pages that show the role.
8. **Audit:** boot `bun run dev`, open DevTools → Network → Fonts and confirm the right files load. Tail of a `bun run build` should list the emitted faces under `_astro/`. Run the no-font-host check from [Sources and licences](sources_And_Licences.md).

## Adding a new weight to an existing font — checklist

1. Add the integer to `weights: [...]` (Fontsource) or a new `variants[]` entry (local) in `astro.config.mjs`.
2. Decide: is this weight LCP-critical? If yes, also add `{ weight: <N>, style: "normal" }` to the `<Font preload={...} />` array.
3. Re-run `bun run dev` — Astro re-fetches and re-emits.
4. Update the audit comment in `astro.config.mjs` with the new weight and what uses it.

## Renaming or moving — checklist

Font registration touches several places. After any change to `name` or `cssVariable`:

1. Grep for the old `cssVariable`:
   ```bash
   grep -rn "--astro_Fnt_Old_Name" src/ astro.config.mjs
   ```
2. Update every `@theme` mapping, every direct `var(--astro_Fnt_...)` reference, and any `<Font cssVariable="...">` usage.
3. For a local font, if the file path changes (folder rename, file rename), also update the `src: [...]` array in `variants[]`.
4. Re-run `bun run build`. Local fonts that point at a non-existent path fail loudly at build time.
