# SVG on the page

How a finished SVG file reaches the page: inline or as an image, how its slot is reserved, how it is described and how it is served. Use it when placing a drawing, an icon or a logo. The loading rules of [Loading and sizing](../Images/loading_And_Sizing.md) apply to SVG files used as images as well.

## Inline or as an image

| Way | Choose it when | What it costs |
|---|---|---|
| Inline `<svg>` in the markup | The page's styles must reach inside (theme tokens, `currentColor`, hover and state), a script animates or draws parts, or one tiny icon would otherwise cost a request | The markup repeats on every page that uses it and is not cached as a file |
| `<img src="x.svg">`, or a CSS background or mask | Static art that needs nothing from the page | The page's styles and scripts cannot reach inside it |

- An SVG loaded as an image decides its light or dark colors itself, from the visitor's system preference, and never from an app's own theme switch. If the app has its own switch, use inline with tokens.
- Scripts inside an SVG do not run when it is loaded as an image. Inline an SVG only when you wrote it. For a file a user or a third party supplied, use `<img>` or sanitize it first.

## Reserve the slot

- Every SVG has a `viewBox`.
- Give the slot its real `width` and `height`, or an aspect ratio in CSS, so the page does not jump while it loads (rule 3 of the skill).
- Do not stretch a drawing to fit. Its stroke weight was chosen for one size ([Drawing rules](drawing_Rules.md)).

## Describe it

- **Decorative** (a backdrop, an ornament, art that adds nothing the words do not say): `alt=""` on an `<img>`, `aria-hidden="true"` on an inline `<svg>`.
- **Meaningful** (a logo, a schematic that carries information): `alt` on an `<img>` that says what it shows. Inline, `role="img"` with an `aria-label` that says the same. Rule 5 of the skill applies.

## Serve it small

SVG is text, so serve it compressed (Brotli or gzip); the build step that does this for a whole site is in the `web-comp-tools` skill. Do not rasterise an SVG to save requests: see the measurements in [Making and shrinking](making_And_Shrinking.md).
