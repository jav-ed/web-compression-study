# Internationalization

Internationalization is the cross-surface contract for published languages: which coverage level each language has, how direction reaches the document and components, how internal destinations resolve when translations are incomplete, and how the final output proves those decisions. This area does not own content schemas, visual component details, font mechanics, or SEO emission. It defines the shared contract and routes those concerns to their owning docs.

## Contracts

- [Language registry and coverage](language_Registry_And_Coverage.md): distinguishes fully supported, partially supported, and published languages; defines which consumers use each derived set; and requires explicit failures when the registry, routes, content, or fallback policy contradict one another.
- [Direction and layout](direction_And_Layout.md): traces direction metadata into `<html dir>`, logical Tailwind and CSS properties, directional icons and motion, physical transforms that still need mirroring, and deliberate `ltr` or `auto` islands inside an RTL document.
- [Localized links and fallbacks](localized_Links_And_Fallbacks.md): defines availability-aware internal links, canonical source targets, per-content sibling checks, explicit user-confirmed language fallback, and the component attributes that connect build-time resolution to browser behavior.
- [Internationalization validation](validation.md): separates source-contract checks, generated-output invariants, and browser verification. Use it before declaring a new language or RTL surface complete.

## Owning Areas

- [Language modes](Language_Modes/language_Modes.md): owns whether the project has one public language or several. Coverage levels inside a multilingual project belong here in Internationalization.
- [Multilingual content](../Content/multilingual.md): owns language sibling folders, stable translation identities, and content coverage.
- [Slugs and IDs](../Content/slug_And_Id.md): owns Unicode-safe public slugs and stable internal IDs.
- [Astro frontmatter routing](../Scripts/astro_Frontmatter.md): owns the build-time resolver implementation and content route index.
- [Links](../Design/Interaction/links.md) and [icons](../Design/Interaction/icons.md): own the visual treatment of direction-sensitive navigation.
- Post chrome (`astro-blog` skill): owns article-navigation geometry and responsive TOC behavior.
- [Arabic rendering](../Fonts/arabic.md) and [CJK rendering](../Fonts/cjk.md): own script-specific font, tracking, weight, and line-height mechanics.
- [Head tags](../SEO/head_Tags.md) and [sitemap and robots](../SEO/sitemap_And_Robots.md): own canonical, hreflang, locale, and crawl-signal emission for real generated siblings.

