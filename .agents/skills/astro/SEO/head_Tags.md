# Head tags

The root Layout (conventionally `src/Layouts/Base_Layouts/Init_Layout.astro`) emits the SEO head-tag block on every page. This doc covers what tags belong there, why, the order they go in, and the prop contract the Layout exposes so pages can override defaults without bypassing the block.

## The complete block

In order — the order matters for a few tags (see [Order rules](#order-rules)):

1. **`<meta charset="UTF-8">`** — must be in the first 1024 bytes of `<head>`. Always first.
2. **`<meta name="viewport" content="width=device-width, initial-scale=1.0">`** — mobile rendering. Always second.
3. **Pre-paint scripts** (theme bootstrap, anything that must run before the first paint to avoid FOUC). `is:inline` so Astro doesn't move them.
4. **Fonts** — `<Font cssVariable="…" preload={…} />`. See [`../Fonts/setup.md`](../Fonts/setup.md).
5. **`<title>`** and **`<meta name="description">`** — the two highest-impact SEO surfaces. Keep title under ~60 chars and description under ~155 chars; longer values are truncated in SERPs.
6. **Image preview policy** — `<meta name="robots" content="max-image-preview:large">`; this permits large search-result previews but does not guarantee one.
7. **Favicon** — SVG first (modern browsers), ICO fallback. Chromium-based browsers silently request `/favicon.ico` and ignore the SVG link, so both are required.
8. **Author / referrer / theme-color** — `<meta name="author">`, `<meta name="referrer" content="strict-origin-when-cross-origin">`, two `<meta name="theme-color">` (light + dark via `media` attribute).
9. **Open Graph** — the full og:* set (see [Open Graph](#open-graph)).
10. **Twitter Card** — `summary_large_image` + title/description/image + site/creator. See [Twitter Card](#twitter-card).
11. **Canonical** — `<link rel="canonical" href={url.href}>`, self-referencing per-language URL.
12. **Hreflang alternates** — one `<link rel="alternate">` per real generated sibling plus `x-default` when the main-language sibling exists. See [Hreflang](#hreflang-and-x-default).
13. **Sitemap link** — `<link rel="sitemap" href="/sitemap-index.xml">`. The `@astrojs/sitemap` integration produces `sitemap-index.xml`; this tag advertises it to crawlers that don't parse robots.txt.
14. **JSON-LD scripts** — one `<script type="application/ld+json">` per schema object. See [JSON-LD](Json_Ld/json_Ld.md).
15. **Analytics** — last, `defer`-ed, so it never blocks any of the above. For self-hosted Umami behind private infrastructure, emit a same-origin script path plus `data-host-url="/"`; Caddy owns the private proxy to Umami.

## Order rules

- `<meta charset>` and `<meta viewport>` are first, in that order. Browsers stop parsing the document if they encounter content before charset.
- Pre-paint scripts (theme bootstrap, language detection that mutates DOM) run before any rendered content — put them in `<head>` early, marked `is:inline`. Putting them after `<title>` is fine; putting them after a `<style>` block that depends on the theme is not.
- Preload links (`<link rel="preload">`, `<Font preload>`) should appear before the resources they preload would otherwise be discovered. Fonts at step 4 — before `<title>` — gives the parser the earliest possible hint.
- JSON-LD goes near the end of `<head>`. Crawlers parse it from anywhere in the document, but it can be large and would otherwise delay other tags.
- Analytics is last. Defer it; analytics scripts have no business participating in the first paint. Do not expose a private analytics hostname in public markup; use a same-origin proxy path such as `/assets/js/i18n.js` and set `data-host-url="/"` so Umami event/API paths resolve from the site root.

## The Layout's prop contract

The root Layout takes the data each page needs to specialise the block. The exact prop names are a project choice, but every project converges on roughly this shape:

```ts
import type { Seo_Data } from "@code/Content_Schemas/schema_Seo";

interface Props {
  mdx_Info: { seo: Seo_Data };
  og_Img_Override?: string;
  alternates?: Record<string, string>;
  extra_Schemas?: unknown[];
  og_Type?: "website" | "article" | "profile";
}

const { mdx_Info, og_Img_Override, alternates, extra_Schemas = [], og_Type = "website" } = Astro.props;
```

Infer `Seo_Data` from the shared Zod schema so content validation and layout typing cannot drift. Internal typed callers do not need another runtime parse. If a caller receives or constructs uncertain data outside that path, validate it at that boundary with the authoritative schema or another suitable runtime validator.

### Image naming boundary

Keep search-result imagery and social-card imagery distinguishable in every
shared API. Use these names consistently:

- `search_Engine_Img_Config` — the authored `mode: "image" | "opt_out"` decision.
- `optimized_Search_Engine_Img` — the result returned by Astro `getImage()`.
- `search_Engine_Img` — the final absolute schema.org `ImageObject` passed through the JSON-LD dispatcher and builders.
- `og_Img`, `og_Img_Url`, or `og_Img_Override` — social-card configuration or output only.

`search_Engine_Img_Config.alt` is both the visible representative image's alt text and the final `ImageObject.caption`. Choose it from the page's central meaning and qualified-reader intent while remaining truthful to the visual; see the "Alt text" page of the `web-media` skill (the section on a representative editorial image). Hard-fail when the visible alt and structured caption differ.

Do not shorten either cross-cutting value to a bare variable or prop named
`image`; that makes it too easy to feed the generated OG card into structured
data. The unavoidable exceptions are Astro's `image()` schema helper and the
literal schema.org/HTML property names such as `image` and `og:image`.

The Layout never reads page-specific data from anything other than `Astro.props` and `Astro.url` — keeping it pure means a wrong tag on a single page can always be traced back to the prop or the source data, not to Layout state leaking across pages. Content-backed pages receive the complete `mdx_Info`; structural pages build the same shape in their frontmatter rather than inventing a second SEO interface.

## Title format

Pick one of two patterns at the project level and apply consistently:

- **Page — Site Name** (em-dash separator). What most sites use. Long-tail SERP-friendly because the unique part comes first.
- **Page · Site Name** or **Page | Site Name**. Same idea, different separator.

Special case: when the page title *equals* the site name (the landing page in many projects), emit just the site name — don't render "Site Name — Site Name".

## Description

- One sentence, 120–155 chars, written for the human who'll click the result. Not a keyword list.
- Make it page-specific. Reusing the site-wide description across every page wastes the highest-impact SEO surface there is.
- For collection pages (blog index, glossary index), summarise what's *in* the index, not a generic site pitch.

## Open Graph

`og:image` is the social-preview card. Do not assume it is also the best image for a search result. The separate `seo.search_Engine_Img` contract points at a real, visible page image and feeds structured data; it may intentionally use a different aspect ratio and source.

The full set the Layout emits on every page:

| Tag | Value | Notes |
|---|---|---|
| `og:type` | `website` / `article` / `profile` | Driven by `og_Type` prop. Default `website`. |
| `og:title` | Page title | Often the same as `<title>` minus the site-name suffix. |
| `og:description` | Page description | Same as `<meta name="description">` unless the page sets an OG-specific override (e.g. shorter for social cards). |
| `og:url` | Canonical URL | Self-referencing per-language URL, same as the `<link rel="canonical">`. |
| `og:locale` | BCP-47 with underscore | `en_US`, not `en-US`. Spec requires underscore. |
| `og:site_name` | Site / brand name | Constant per project. |
| `og:image` | Absolute URL | Always emit when an image is available. Crawlers reject relative URLs. |
| `og:image:width` | `1200` | Required by Twitter/X and several other crawlers to lay out the preview. |
| `og:image:height` | `630` | Same. |
| `og:image:type` | `image/webp` | The OG pipeline emits WebP. Derive it from the same format constant (`og_Img_Format`) as the file extension, so the tag cannot drift from the file. |
| `og:image:alt` | The text on the card (title and description) | Accessibility for screen readers on platforms that render alt text. The general rule is in the `web-comp-tools` skill, page "Per-page cards, what every site does". |
| `og:locale:alternate` | BCP-47 with underscore | One per other real page sibling. |

**Keep the `<head>` tag.** HTML5 lets a page drop `<head>` and minifiers do it. Facebook still reads the meta tags, but LinkedIn, X and Mastodon then ignore `og:image` completely. If a minifier is in the build, it must keep `<head>` (for `@swc/html`: `tagOmission: "keep-head-and-body"`), and the built HTML should be checked for it.

**OG title vs HTML title.** If the project's HTML title format adds a suffix (" — Site Name"), the OG title should usually be the raw page title without it. Crawlers truncate around 55–60 chars, and the suffix wastes that budget on social cards. Either compute both from a single source (`title`) plus a `fullTitle` derivation, or expose an `og_title` override on the SEO schema.

**OG description vs HTML description.** Same field by default. Override per page only when the social card benefits from different copy (shorter, line breaks via `\n`, dropping prefixes like "CV:" that help in browser tabs but waste space on cards).

## Twitter Card

`summary_large_image` is the right card type for every page in this org. The smaller `summary` card doesn't render large enough to be useful.

| Tag | Value | Notes |
|---|---|---|
| `twitter:card` | `summary_large_image` | Constant. |
| `twitter:title` | Same as `og:title` | Twitter reads `og:title` as a fallback but emit explicitly. |
| `twitter:description` | Same as `og:description` | Same reasoning. |
| `twitter:image` | Same as `og:image` | Same. |
| `twitter:site` | `@handle` | Omit if the site has no Twitter/X account — emit conditionally, not as a hardcoded empty string. |
| `twitter:creator` | `@handle` | Same as `twitter:site` for single-author sites. Per-author only when the project has multiple authors with distinct handles. |

**Conditional emission pattern.** The handle lives in `Data/Common/mandatory_Inp.ts` as `twitter_Handle`. Set it to an empty string when unused; the Layout emits the tags only when the value is truthy:

```astro
{twitter_Handle && <meta name="twitter:site"    content={twitter_Handle} />}
{twitter_Handle && <meta name="twitter:creator" content={twitter_Handle} />}
```

Never hardcode `content=""` — an empty `twitter:site` tag is noise and some parsers treat it as a signal. Omit entirely when unused.

## Canonical

```astro
<link rel="canonical" href={canonicalUrl} />
```

Always self-referencing. Per-language URL — the German page's canonical is the German URL, not the English one. Hreflang handles the cross-language relationship; canonical handles "this is the URL to credit".

Compute it from the production `site:` (set in `astro.config.mjs`) plus `Astro.url.pathname`:

```ts
const canonicalUrl = new URL(Astro.url.pathname, site_Domain).toString();
```

Reading `Astro.url.href` directly works in production but breaks in dev (uses `localhost`). Always build from the production `site:`.

## Hreflang and x-default

Two source modes are safe, but both should produce one verified `full_Url_By_Lang` map before the layout emits tags:

**Mode 1 — translated-slug pages** (blog posts, glossary entries, anything whose URL slug differs per language). Sister-entry resolution supplies `full_Url_By_Lang: { de: "/de/blog/karies", en: "/en/blog/cavities", es: "/es/blog/caries" }`. Missing languages are absent from the map.

**Mode 2 — verified parallel-slug pages** (structural pages that every fully supported language emits). The page helper can build `full_Url_By_Lang` by swapping the first segment only for languages whose route contract guarantees that path. Do not use path-prefix swapping for partially supported languages or sparse collections.

```astro
{Object.entries(full_Url_By_Lang).map(([lang, pathname]) => {
  const bcp = bcp_From_Url[lang];
  if (!bcp) {
    throw new Error(`Init_Layout: missing BCP-47 code for hreflang "${lang}"`);
  }
  const alternate_Url = new URL(pathname, site_Domain).toString();
  return <link rel="alternate" hreflang={bcp} href={alternate_Url} />;
})}
```

For partial languages, require an actual sibling map even when slugs happen to match. The registry proves a language is published; it does not prove that this page exists in that language.

**x-default.** Points at the `main_Lang` variant — the language to serve when the visitor's preferences match nothing in the published set. Emit it *after* the per-language alternates. If the main-language translation doesn't exist for this page, omit `x-default` entirely rather than advertising a non-existent URL.

**Trailing slash.** Whatever the project's canonical form is (with or without trailing slash), every hreflang URL and the canonical must match it. Mismatched trailing slashes cause Google to treat the variants as separate URLs and fragment the link equity.

## Theme-color

```astro
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)" />
<meta name="theme-color" content="#0e0f12" media="(prefers-color-scheme: dark)" />
```

Sets the browser chrome / status-bar tint on Safari iOS, Chrome Android, and several PWA contexts. Two entries with `media` queries so light and dark themes get the right tint. Values must mirror the project's `--background` token from `Styles/theme.css` for each mode.

**CSS custom properties cannot be used in `<meta>` attributes.** `content="var(--background)"` does not work — the browser reads the attribute before the CSS cascade runs. The value must be a static hex string. Derive it by converting the token's `oklch(…)` value to hex (a small Python/Node snippet or browser DevTools color picker is the reliable path; eyeballing oklch is error-prone). Add a comment in the Layout pairing the hex with the source token so the next theme change knows which value to update:

```astro
<!-- Light: oklch(1 0 0) = #ffffff | Dark: oklch(0.17 0.005 264) = #0e0f12
     CSS vars cannot be used in meta content — values mirror --background from theme.css -->
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)" />
<meta name="theme-color" content="#0e0f12" media="(prefers-color-scheme: dark)" />
```

## Favicon

```astro
<link rel="icon" type="image/svg+xml" href="/favicon.svg" />
<link rel="icon" href="/favicon.ico" />
```

Both are required. Firefox and most modern browsers honour the SVG. Chromium-based browsers (Chrome, Brave, Edge, Vivaldi, Opera) silently request `/favicon.ico` regardless of the `<link>` tag — without the ICO they show a fallback / log a 404. Drop both files in `public/`.

## Add or rename — checklist

Adding a new SEO-relevant tag to the head block:

1. Decide the order it goes in (see [Order rules](#order-rules)).
2. If the value varies per page, expose it as a Layout prop — never compute it from `Astro.locals` or globals; that hides the dependency from page templates.
3. If the value is constant per project, source it from `src/Data/Common/` not from a hardcoded string in the Layout.
4. Add the tag to the OG / Twitter sections together if it's a content tag that crawlers expect on both surfaces (title, description, image).
5. Test in production-ish mode (`bun run build && bun run preview`) — dev mode's `localhost` URLs make canonical/OG/hreflang inspection misleading.

Adding a new published language:

1. Add the language to the correct full or partial registry in `Data/Common/mandatory_Inp.ts`. See [Language registry and coverage](../Internationalization/language_Registry_And_Coverage.md).
2. Make sure the BCP-47 mapping (`bcp_From_Url`) and the OG-locale mapping (`og_Locale_From_Url`, which uses underscore form) include the new lang.
3. Trigger a build and inspect representative pages. A new `og:locale:alternate` or `<link rel="alternate">` should appear only where the corresponding page was generated.
