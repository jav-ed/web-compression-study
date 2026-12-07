# Font sources and licences

Every font a site ships needs a written source and a licence that allows serving it. The site is self-hosted: no page, stylesheet, or script loads a font from Google or any other font host (the rule and its reasons are in [Setup](setup.md#no-google-fonts-ever)). This page is how a project proves that and keeps the paper trail. It is working practice, not legal advice; when a licence is unclear, the owner decides.

## The record

Keep one document in the project's docs (a brand or decisions area fits) that states, in this order:

1. The sentence that all fonts are self-hosted and Google Fonts is never used.
2. A table with one row per role: family, file in the build, source (package and version, or URL and date), licence, and where the licence text sits.
3. The SHA-256 of each file.
4. Anything unresolved, with the route to resolve it.

Link it from the project's Decisions page and from the comment at the top of `font_Config.js`, so the next person who changes a font finds it.

## Where the files come from

- **Fontsource provider.** Astro fetches from Fontsource's API and the jsDelivr CDN at build time and ignores the version in `package.json`. The record therefore names the Fontsource package and the version you verified, and the hash of the file that actually ended up in the cache.
- **Local files.** Take them from the Fontsource npm package at an exact version (`https://cdn.jsdelivr.net/npm/@fontsource-variable/<id>@<version>/files/<id>-latin-wght-normal.woff2`) or from the font's own release, never from a CDN link of unknown age. The helper `Code/fetch_Font.ts` does exactly this and prints the record row ([Setup](setup.md), "Getting the file"). The package also carries the licence file and `metadata.json` (licence type, copyright line, upstream source).
- **Origin of Fontsource families.** `metadata.json` names the upstream. Many entries say `github.com/google/fonts`: that is the open-source repository the OFL files were published in, not the Google Fonts service. Say so in the record, so nobody reads "google" in the metadata and assumes a runtime dependency.

## Licence check

- **SIL Open Font License 1.1** (most Fontsource families): bundling, self-hosting, and serving on a website is allowed. The copyright line and the licence must travel with the files. Put the licence text beside the font files as `OFL.txt` (the Fontsource package ships it as `LICENSE`); the files also keep their copyright line and licence URL in their own metadata.
- **End-user licences** (many free-to-download fonts, such as old Arabic and Urdu faces): read the text. A clause that forbids distribution or modification means a website cannot serve the font, because every visitor's browser receives a copy, and a WOFF2 conversion is a modification. Such a font needs written permission or an open replacement. If the owner decides to ship it meanwhile, record that decision and its date next to the font.
- **Read what a file declares about itself:**

```bash
node --input-type=module -e 'import * as f from "fontkit"; const o = f.openSync(process.argv[1]); console.log(o.copyright, o.getName("licenseURL"), o.getName("license"))' path/to/font.woff2
```

Run it from the project root so `fontkit` resolves (it is already a dependency wherever OG cards or Mermaid text measuring run; otherwise `bun add -d fontkit`). An empty or `null` `license` with a `licenseURL` pointing at the OFL is normal for OFL fonts; a long licence text in the file is a signal to read it.

## Proof checks

Compare a local file with its source, byte for byte:

```bash
curl -sfL "https://cdn.jsdelivr.net/npm/@fontsource-variable/<id>@<version>/files/<id>-latin-wght-normal.woff2" -o /tmp/ref.woff2
cmp /tmp/ref.woff2 src/Assets/Fonts/<Family>/<File>.woff2 && echo identical
sha256sum src/Assets/Fonts/<Family>/<File>.woff2
```

Confirm the built site loads nothing from a font host (run after `bun run build`; no output means clean):

```bash
grep -rIl -E "fonts\.googleapis|fonts\.gstatic|cdn\.jsdelivr|fontsource\.org" dist --include='*.html' --include='*.css' --include='*.js'
grep -rn -E "fonts\.googleapis|fonts\.gstatic|@import url\(" src --include='*.css' --include='*.astro' --include='*.ts' --include='*.js'
```

Check which axes a file has, for example before accepting a Fontsource file or after an Astro upgrade:

```bash
node --input-type=module -e 'import * as f from "fontkit"; console.log(Object.keys(f.openSync(process.argv[1]).variationAxes))' dist/_astro/fonts/<file>.woff2
```

`["wght"]` is weight-only; `opsz` or `wdth` in the list means the larger all-axes file.

## When a face is unresolved

Record it as an open item in the project's task or launch document, say plainly what is unconfirmed, and name the two routes: written permission from the rights holder (keep the reply in the repository), or an open replacement tested against the real content. Whether the face ships meanwhile is the owner's call; write that decision down.

An open candidate for Qur'anic Arabic is Amiri Quran (Fontsource `@fontsource/amiri-quran`, SIL OFL 1.1, single weight 400). Test it on the verified Ayat for correct marks and pause signs before choosing it.
