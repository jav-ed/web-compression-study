# Fonts

Everything about loading, configuring, rendering, and runtime-swapping fonts in Astro projects in this org. Fonts has its own folder because it grew past one cohesive file — provider config, the variable chain pattern, runtime swap UI, language-specific rendering, and performance verification each warrant their own doc.

For binary asset *placement* (where `.woff2` files live on disk), see [`../Assets/assets.md`](../Assets/assets.md). This folder is about the system that consumes them.

## Routing

- [Bootstrap](bootstrap.md): the project-setup view of the font system. The slot=category convention (Modern=sans, Elegant=serif, Precise=mono), the three real edit points (`font_Config.js`, `fonts_Base.css`, the rare `Init_Layout.astro` touch), a dependency map showing how five consumers derive from `font_Config.js`, what auto-inherits at runtime vs. what bakes at build (the Mermaid caveat), single-bundled-font and two-or-more-font playbooks, and a six-step project audit checklist. Open this when starting a new repo, picking which fonts to ship, or auditing an inherited project.
- [Setup](setup.md): the everyday doc — Astro Fonts API config in `astro.config.mjs`, the two providers (`fontProviders.fontsource()` and `fontProviders.local()`), why Google Fonts is never used (privacy / GDPR), when to use local files instead of Fontsource (extra variable axes, no Fontsource entry) and how to get such a file once as WOFF2 (`fetch_Font.ts`, including TTF/OTF conversion), scoping a preload to the pages that show a font, `--astro_Fnt_<Family>` cssVariable convention, the two-vs-four-layer variable chain (bridge vars + semantic tokens + Tailwind preference), preload strategy from the root Layout's `<head>`, the weights-default-to-`["400"]` gotcha, and add/rename checklists. Start here for any "how do I add / change / wire up a font?" question.
- [Sources and licences](sources_And_Licences.md): proving a site is self-hosted and Google-free, the written font record (source, version, licence, SHA-256), what the OFL and end-user licences allow on a website, reading a font file's embedded licence and axes, comparing a local file with its source, and what to do with a face whose licence blocks redistribution. Open when adding or replacing a font, auditing an inherited site, or after an Astro upgrade changes font files.
- [Variable chain](variable_Chain.md): how an Astro font becomes a Tailwind token your components use: the two-layer default, the four-layer bridge for runtime switching or JS that reads font names, and the semantic tokens to reference. Open it when a font does not reach a component, or a chart or canvas library misses the font.
- [Arabic rendering](arabic.md): system-font versus bundled-font strategy, joined-form-safe tracking resets, optical sizing by role, shared Tailwind compact/body token overrides, inherited component weights, semantic display-title roles, page-specific composition boundaries, and computed-style validation. Open when adding an Arabic locale, reviewing small labels or eyebrows, or correcting Latin display metrics on Arabic pages.
- [CJK rendering](cjk.md): rules for `zh` / `ja` / `ko` pages and OG images — the negative-tracking ban (Tailwind v4 `--tracking-tight` override + arbitrary-value attribute-selector belt-and-braces + prose heading reset), the weight ceiling for OG image generation (no `bold`/`extrabold` on CJK strings; downshift table), the `b_Cjk` detection regex, and the relationship to non-CJK prose. Open when adding or modifying a CJK locale, working on the OG image generator, or auditing typography on a CJK page.
- [Performance & debugging](performance.md): what `<Font />` actually emits in the page HTML (the `<style>` block with `@font-face` + the `<link rel="preload">` entries), how to verify font loading in DevTools (Network → Fonts, Coverage panel, Performance timeline), the `dist/_astro/` build output (content-hashed filenames, typical sizes), cache behavior across builds and how to force a clean re-emit, and the relative impact ranking of preload / display / subsetting / format choices. Open when fonts are slow, when a face isn't loading, when a build emits unexpected files, or when an LCP audit fingers a font as the bottleneck.

## When to open which

- "I'm starting a new project / inheriting one, where do fonts plug in?" → [Bootstrap](bootstrap.md)
- "Which file gets edited when I change which font is the body?" → [Bootstrap](bootstrap.md), Three edit points + Dependency map
- "Does Mermaid follow Reader Settings?" → [Bootstrap](bootstrap.md), What inherits automatically table
- "How do I add a font?" → [Setup](setup.md), Adding a new font checklist
- "I need the font file itself, as WOFF2" → [Setup](setup.md), Getting the file (the `fetch_Font.ts` helper downloads, converts, and records it)
- "Why doesn't `font-bold` render?" → [Setup](setup.md), Weights gotcha
- "I'm building a reader-facing font picker" → the Reader settings page of the `astro-blog` skill
- "A JS-driven chart / canvas / diagram lib doesn't pick up the right font" → [Variable chain](variable_Chain.md), four-layer chain section (look for `getPropertyValue` caveat)
- "We're adding Arabic or auditing Arabic text sizes" → [Arabic rendering](arabic.md)
- "We're adding Chinese / Japanese / Korean" → [CJK rendering](cjk.md)
- "Lighthouse is complaining about the LCP and points at a font" → [Performance & debugging](performance.md)
- "The font file isn't in `dist/`" → [Performance & debugging](performance.md), build output section
- "Where does this font file come from, and may we host it?" → [Sources and licences](sources_And_Licences.md)
- "Is the site really free of Google Fonts?" → [Sources and licences](sources_And_Licences.md), Proof checks
- "Fonts look or weigh different after an Astro upgrade" → [Setup](setup.md), extra variable axes, then [Sources and licences](sources_And_Licences.md), axes check
