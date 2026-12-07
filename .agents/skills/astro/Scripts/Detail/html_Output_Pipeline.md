# HTML output pipeline

Developer background, not needed for normal use: read it when you change `minify_Html.js` or `requote_Meta_Tags.js`, adjust Vite's JS or CSS minifier settings, change how JSON-LD is escaped, or debug a crawler reporting a markup or structured-data error on built pages. Ordinary use is on [Scripts/Build](../build.md).

## HTML minify and meta requote order

`minify_Html.js` runs first during `astro:build:done` and wraps `@swc/html`.
It preserves explicit `<head>` and `<body>` tags with
`tagOmission: "keep-head-and-body"` because social crawlers need the document
head to locate OG metadata.

Do not confuse this HTML pass with Vite's asset minifiers. Vite 8's
`build.minify` minifies bundled client JS with Oxc by default, and
`build.cssMinify` controls bundled CSS minification. Those asset minifiers do
not rewrite the final generated HTML head and do not decide whether OG `<meta>`
tags keep crawler-safe quoting.

Vite 8 does not install esbuild; it is an optional peer dependency (`^0.27 ||
^0.28` on Vite 8.3). A config that sets `build.cssMinify: "esbuild"` therefore
needs `esbuild` as its own devDependency, within Vite's peer range.

Keep the custom HTML minifier focused on generated HTML only: `minifyJs: false`
and `minifyCss: false`. This avoids a second minifier rewriting inline boot
scripts, theme tokens, or style attributes after Vite/Astro have finished their
own asset work. In an Astro 7 check on 2026-07-03, this narrow setup
kept the crawler contract and preserved most of the compressed-size win versus
removing the HTML minifier entirely.

SWC may still remove quotes from valid HTML attribute values such as
`property=og:image` or `content=https://example.com/card.webp`.

### JSON-LD safety after minification

Treat crawler-safe JSON-LD escaping as part of the final HTML boundary. Schema
text can contain example markup such as `<meta http-equiv=refresh>`. Although
that text is valid JSON, search-engine structured-data parsers may interpret
the raw `<...>` sequence as markup and report a misleading syntax error such
as `Missing ',' or '}'`.

After `@swc/html` returns its minified code, find only complete
`<script type="application/ld+json">...</script>` blocks and replace every
literal `<` in each JSON body with `\u003c` before writing the HTML file.
Apply this after `minifyJson`: SWC decodes a `\u003c` escape added in the Astro
layout back into a literal `<`.

Keep later post-processors out of complete script blocks. After the full build,
scan final `dist/**/*.html` and require both conditions:

1. Every JSON-LD body passes `JSON.parse`.
2. No JSON-LD body contains a raw HTML-like `<...>` sequence.

This changes only the serialized source. JSON decoding restores the original
text, so visible content and structured data keep the same meaning.

`requote_Meta_Tags.js` runs after minification. Its scope is deliberately
narrow: for each built HTML file, it inspects only the `<head>...</head>` block,
then only `<meta ...>` tags inside that head. It re-quotes unquoted attributes
for crawler-sensitive metadata and skips anything already inside single or
double quotes. Do not widen this pass to the body; metadata that crawlers parse
belongs in the document head, and body-wide post-processing can corrupt valid
content such as meta-refresh values.
