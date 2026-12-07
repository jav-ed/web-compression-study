# Internationalization: Validation

Internationalization validation has three layers: source contracts, generated-output invariants, and rendered browser behavior. A production build alone proves neither typography nor interaction, while browser inspection alone cannot prove every generated link.

## Source Contracts

Audit the implementation before running tools:

- Every published language has BCP metadata, an endonym, and a text direction.
- Fully and partially supported languages are separate registry sets.
- Partial routes are emitted only when a real content sibling exists.
- Stable translation identities are independent of localized slugs.
- Internal links use the localized resolver instead of handcrafted paths.
- Direction-sensitive layout uses logical properties where possible.
- Directional icons mirror together with their motion.
- Script typography neutralizes incompatible tracking and supplies sufficient line-height.
- LTR and automatic-direction islands are narrow and intentional.

Use `rg` to review patterns across the repository. Do not patch only the first visible example.

## Generated-Output Invariants

Run the normal production build and validate final HTML after every minifier and post-processor has finished. The validator should hard-fail when:

- an internal anchor points to a route that was not generated;
- a partial-language page links directly to a fallback language without fallback metadata;
- `data-requested-lang`, `data-fallback-lang`, `hreflang`, and the URL disagree;
- the fallback target has no readable HTML;
- a fallback is stale because the target advertises a real sibling in the requested language;
- hreflang advertises a URL that was not generated;
- a required shared chrome region is absent or structurally malformed.

Report how many language-specific pages and anchors were checked. Counts make it easier to notice that a validator silently stopped scanning part of the output.

Implement the check as a standalone integration on `astro:build:done` (see [Scripts/Build](../Scripts/build.md)): first index every generated HTML route, then scan the anchors of each partial-language output tree against that index.

## Browser Matrix

Inspect representative pages rather than every route with the same shape:

| Surface | Narrow viewport | Wide viewport |
|---|---|---|
| Language-root landing | hierarchy, wrapping, overflow | mirrored composition, navigation |
| Content page | headings, mixed-direction values | grids, CTAs, side content |
| Blog article | inline or overlay TOC | sticky rail, active path, reader controls |
| Missing translation link | dialog copy, focus, cancel | confirmed navigation and keyboard behavior |
| Available translated link | direct navigation | no fallback dialog |

For each representative page verify:

- `<html lang>` and `<html dir>`;
- no horizontal overflow;
- readable computed font size and line-height for headings, body, and compact labels;
- component-owned font weights remain distinct across languages instead of being flattened by a script-wide selector;
- neutral tracking for scripts that must not use Latin letter-spacing;
- logical ordering and alignment;
- correct icon direction and hover motion;
- keyboard focus, Escape, and focus return for dialogs;
- console errors independently from visual layout.

Use concrete computed measurements when judging typography. Compare the same semantic role at the same viewport and record font size, line-height, weight, and letter-spacing. A screenshot can reveal a problem, but it cannot establish those rendered values by itself.

## Completion Rule

Do not claim full language or RTL support while any required layer is unverified. Record separately:

- build result;
- type or framework diagnostics;
- generated-output validator result;
- browser pages and viewport sizes checked;
- console and accessibility findings.

A passing build does not erase type diagnostics or browser errors.
