---
name: astro
description: Astro project conventions for folder layout, multilingual routing and RTL, styling, content, assets, fonts, Scripts, Utils and browser validation. Use when working on pages, components, routes, languages, links, styles, scripts, content, assets, fonts or visual testing in any Astro project.
---

# Astro

Conventions for Astro projects in this org: where code lives, multilingual routing and RTL, styling, content collections, assets and images, fonts, SEO, build scripts and browser validation. The pages teach the patterns and the reasons behind them; copyable source files sit next to the page that explains them.

## Common case

- **Tooling.** Always Bun, never npm or pnpm. The dev server runs with `bun run dev` on port `4321`. A workspace that runs several apps shifts each to its own port, so check `astro.config.mjs` or `ss -tlnp | grep 432` before assuming. For a second server next to a running one use `bun run dev --port <free port> --ignore-lock` (Astro 7.1+). To check the built site, `bun run build`, then `bun run preview --background` (7.2+), managed with `bunx astro preview status|logs|stop`. `bun run build --timings` (7.4+) shows where build time goes. Details: [Browser navigation](./Debug_Validation/browser_Nav.md).
- **Where code lives.** Build and browser code in `src/Scripts/`, shared leaf data and pure helpers in `src/Utils/`, infrastructure constants in `src/Data/`, content in `src/Content/`, CSS in `src/Styles/`, images and local fonts in `src/Assets/`, manual CLI tooling in the root `Code/`.
- **Naming.** `improved_Camel_Snake`: `PascalCase` folders, `snake_Case` files, no numeric prefixes on code (content collections may have them). The rules and the "where does a new file go" table are in [File structure](./file_Structure.md).
- **Usage first.** Open the usage page of an area. Where a `Detail/` folder sits beside it, that folder holds developer background (how the pipeline works inside, what breaks on a rename) and its parent page says when to open it. Read `Detail/` only when you change or debug the machinery.
- **Entry pages.** An area with five or more pages has a `linker_<Topic>.md` that routes inside it. Smaller areas are linked from here.
- **Reference projects.** The pages name no project. [Reference projects](./reference_Projects.md): which real project backs which pattern, and how to treat a project as evidence (check the checkout and its history before calling something absent; when a documented component is missing, stop and ask to be routed to the project that owns it).

## Navigation

### Code layout

- [File structure](./file_Structure.md): the three code locations, the leaf-layer rule, naming, numeric-prefix rules and the placement table. Use for any "where does this go" or naming question.
- [Scripts](./Scripts/linker_Scripts.md): pipeline and browser code in `src/Scripts/` (build plugins, frontmatter helpers, schemas, translations, OG manifest). Use for any build, browser-boot or generator work.
- [Data](./Data/data.md): infrastructure constants (languages, domain, OG contract, dev flags) and how they differ from `Utils/`. Use before adding a site-wide constant.
- [Utils](./Utils/utils.md): leaf-layer helpers, with `common.md` and `feature_Utils.md` for the `Common/` and per-feature split. Use when adding a shared pure helper.
- [Props and runtime validation](./Debug_Validation/props_Validation.md): Zod-derived types, `interface Props`, and runtime schemas only where input is uncertain. Use when adding props or runtime inputs.
- [Browser navigation](./Debug_Validation/browser_Nav.md): playwright-cli, dev-server and background-preview commands and flags, screenshot locations. Use for visual checks and diffs.
- [Astro version upgrade](./Debug_Validation/version_Upgrade.md): baseline-then-compare checklist for a minor or major Astro bump: coupled packages (Node, sharp, esbuild, integrations, Vite), file-list, HTML, font and OG-card comparisons, cold-cache timing. Use when upgrading Astro or reviewing someone else's upgrade.

### Content and languages

- [Content](./Content/linker_Content.md): collections, folder layout, schemas, slugs and IDs, multilingual organization, and the add-a-collection playbook.
- [Internationalization](./Internationalization/linker_Internationalization.md): language registry, partial languages, RTL, localized links, final-output checks.
- [Language modes](./Internationalization/Language_Modes/language_Modes.md): what changes when a project has one public language or several.
- [Page routes](./Internationalization/page_Routes.md): the `src/pages/` side of routing and the bracket-file idiom.
- [Custom 404 pages](./Custom_404/custom_404.md): Astro-backed localized 404s served by Caddy with the real 404 status.

### Look and media

- [Styles](./Styles/styles.md): CSS organisation, Tailwind versus CSS, tokens, layers and breakpoints.
- [Design](./Design/linker_Design.md): which token or pattern to use for color, type, spacing, interaction and AI-image disclosure.
- [Fonts](./Fonts/linker_Fonts.md): font setup (self-hosted only, never Google Fonts), font sources and licences, the variable chain, Arabic and CJK.
- [Assets](./Assets/assets.md): where image files and local fonts live, import patterns, rename checklist.
- [Images](./Assets/image.md): `<Picture>` versus `<Image>`, the picture wrappers and policy by surface, the Astro syntax for loading and formats. The rules behind them (formats, loading, sizes, alt text, LCP) are in the `web-media` skill.
- [Icons](./Assets/icons.md): Lucide-only policy, Vite alias, SVGO, RTL mirroring.

### Pages and discovery

- [SEO](./SEO/linker_Seo.md): head tags, JSON-LD, sitemap and robots. The OG image pipeline is in [OG images](./Scripts/og_Images.md).

### Related skills

Separate skills, installed only in the projects that use them. If one is not in `.agents/skills`, the project does not need it.

- `astro-blog`: the long-form post system (MDX components, markdown pipeline, typography, covers, charts, diagrams) and the reading chrome around an article (table of contents, contents rail for long pages such as legal pages, series navigation, the reader-settings Aa panel).
- `industry-sites`: dentist-practice design register, typography, Tier 3 notes and the German legal pages (Impressum, Datenschutz, sample pages).
- `codex-images`: AI-generated images under one set of content rules, made with Codex or by a person from copy-paste prompts, and converting delivered files to WebP.
- `self-hosted-maps`: self-hosted MapLibre vector maps and the map-server handoff.

### Outside this skill

- The image rules that hold on every framework (formats and conversion, loading and sizing, alt text) are the `web-media` skill; this skill keeps the Astro wiring.
- Deployment (Woodpecker pipeline, Caddy host, rollback) is the `ci-cd` skill. The tools its steps call (OG renderer, compressor, IndexNow) are in the `web-comp-tools` skill. The Astro pipeline is `install → build → og_images → compress → deploy`.
- Accessibility audit: use the `audit_Jav` skill.

## Files to copy

Each file's reasoning is on the page next to it; if a project deviates, update the file first, then copy out.

- [`Code/find_Unused_Images.ts`](./Code/find_Unused_Images.ts): reports source images with no explicit runtime reference; never deletes. Read [Assets](./Assets/assets.md) before acting on its list.
- [`Code/fetch_Font.ts`](./Code/fetch_Font.ts): gets a local font file once as WOFF2 (from a pinned Fontsource package, or converted from TTF/OTF), writes its licence text beside it and prints the SHA-256 and a font-record row. Run in place from the project root: `bun .agents/skills/astro/Code/fetch_Font.ts fontsource <id> --version <x.y.z> --out <dir> --name <File_Name>`. Usage and rules: [Fonts setup](./Fonts/setup.md), "Getting the file".
- [`Code/font_Files.js`](./Code/font_Files.js): finds the font file behind a font role for the OG manifest builder and the Mermaid text measuring: a local role from its configured path, a Fontsource role from Astro's font cache with exactly one match required. Copy it to `Code/shared/font_Files.js`; needs `fontkit`. Why it fails on leftovers: [OG images pipeline internals](./Scripts/Detail/og_Images_Pipeline.md).
- [`Assets/svgo_Config.ts`](./Assets/svgo_Config.ts): SVGO config for `experimental.svgo`; see [Icons](./Assets/icons.md).
- [`Content/Templates/seo_Schema.ts`](./Content/Templates/seo_Schema.ts): `build_Seo_Schema(context)` for every collection's frontmatter.
- [`Content/Templates/og_Img_Schema.ts`](./Content/Templates/og_Img_Schema.ts): `og_Img_Schema` for generated OG copy; used with the `Data/Og_Img` pipeline.
- [`Design/ai_Image_Badge.css`](./Design/ai_Image_Badge.css): the CSS-only `ai-image` disclosure badge; see [AI image labeling](./Design/ai_Image_Labeling.md).
