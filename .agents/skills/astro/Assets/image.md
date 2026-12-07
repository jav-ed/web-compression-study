# Images

Astro's image pipeline (`astro:assets` + Sharp) generates responsive AVIF/WebP variants at build time. In this codebase, **`<Picture>` is the default** for almost every image — it emits multiple breakpoint variants and lets the browser pick the right one for the device. `<Image>` (single fixed size, no responsive variants) is a rare exception for tiny decorative assets — covered at the very bottom of this file.

The rules that hold on every framework (format, loading, sizing, alt text, the LCP image) are in the `web-media` skill, which this page names wherever it leaves them out; this page keeps the Astro mechanics. This is the usage view: which wrapper to reach for, the decision flow, the raw-`<Picture>` checklist when no wrapper fits, the LCP playbook, the picture-surface audit, and common pitfalls. For *where* image files live on disk and how to import them, see [assets.md](./assets.md). Do not load the developer detail for normal use. Read [Image pipeline internals](./Detail/image_Pipeline.md) only when changing breakpoints, debugging an unexpected emit, or porting the build-time machinery (how `<Picture>` expands, Sharp behaviour).

## The four picture wrappers

This codebase has four named picture wrappers, each owning a specific policy. **Prefer one of these over raw `<Picture>` whenever the surface matches.** Three live in `src/Components/Common/Pictures/`; the fourth lives in `src/Components/Mdx/Default/Media/` because it carries prose-specific extras (lightbox, figure/caption, gallery).

### `Hero_Picture` — generic design heroes

Location: `src/Components/Common/Pictures/Hero_Picture.astro`

For large design-led heroes and editorial panels where **the caller/layout owns the aspect ratio** and supplies an explicit `sizes` contract. The wrapper centralises AVIF/WebP output, hero-scale candidate widths, async decoding, and the LCP `priority` switch — but it stays aspect-ratio-agnostic so the caller decides whether to wrap with `aspect-[X/Y]` + `object-cover` (forced crop) or pass `w-full h-auto` (source-owned ratio).

Used by: `src/Components/Landing/Hero.astro` (landing diptych).

### `Blog_Cover_Picture` — blog post cover

Location: `src/Components/Common/Pictures/Blog_Cover_Picture.astro`

For the blog post cover specifically. Hard-coded as LCP-priority (`loading="eager"` + `fetchpriority="high"`) with a column-bounded `sizes` contract matching the article's max-w-3xl slot and the `[720, 960, 1280, 1600]` candidate ladder.

Expected source: **16:9, crop-safe** — the same source is reused by `Blog_Row_Thumbnail_Picture` at 4:3.

Used by: `src/Components/Posts/Cover_Hero.astro`.

### `Blog_Row_Thumbnail_Picture` — blog index thumbnail

Location: `src/Components/Common/Pictures/Blog_Row_Thumbnail_Picture.astro`

For the small thumbnail on the blog index row. Lazy by default, small candidate ladder (`[240, 360, 480, 720]`), `sizes` matched to the ~192px desktop slot. Reuses the cover source and crops it into 4:3 via `object-cover`.

Used by: `src/Components/Pages/Blog/Blog_Post_Row.astro`.

### `Post_Img` — MDX/prose images

Location: `src/Components/Mdx/Default/Media/Post_Img.astro`

For inline images inside MDX content — blog posts **and** static MDX pages like `first-visit.mdx`. Owns the prose-image policy: explicit candidates, AVIF/WebP, lightbox wiring, optional figure-with-caption mode, column-bounded rendering, and a deliberately generous desktop `sizes` hint for sharper DPR=1 downsampling. See the `Post_Img` page of the `astro-blog` skill.

Used by: any `.mdx` content file via the MDX component map.

## Which wrapper for which case

| Surface | Use | Notes |
|---|---|---|
| Inside `.mdx` content | `Post_Img` | Includes lightbox + figure/caption; stays bounded by the prose column. |
| Blog post cover | `Cover_Hero.astro` (wraps `Blog_Cover_Picture`) | Don't use raw `<Picture>` here. |
| Blog index row | `Blog_Post_Row.astro` (wraps `Blog_Row_Thumbnail_Picture`) | Don't use raw `<Picture>` here. |
| Design hero, editorial panel | `Hero_Picture` | Caller owns aspect via wrapper class and supplies `sizes`. |
| **Any other surface** | Inspect the consumer layout. Reuse an existing wrapper only if it matches the policy. Otherwise raw `<Picture>` with the checklist below. Create a new named wrapper only if the surface repeats (≥3 call sites with shared policy) or is high-impact. | |

## AI-generated image disclosure

For known AI-generated images, add `ai-image` to the existing `<Picture>` or picture-wrapper class, preserving its layout classes, for example `class="ai-image h-auto w-full"`. The class must reach the direct `<img>` child of `<picture>`. Keep it on small thumbnails too; the shared CSS handles visibility by rendered size.

[AI image labeling](../Design/ai_Image_Labeling.md): the full usage contract, shared CSS template, physical upper-left placement, image-relative sizing, small-image cutoff, optional smaller variant, localized disclosure, and accessibility checks. Read when adopting or changing the badge. Keep image formats, alt descriptions, loading, and `sizes` under the existing picture policy.

## Alt text

Every wrapper takes `alt`. How to write it (empty only for decorative images, the method for the description of a representative editorial image, and keeping the visible `alt` and the JSON-LD `ImageObject.caption` equal, with a hard fail when they differ) is the "Alt text" page of the `web-media` skill. Each translated page needs a description written in its own language.

## Raw `<Picture>` is allowed — with a checklist

When none of the four wrappers fits, raw `<Picture>` from `astro:assets` is acceptable. The global config in `astro.config.mjs` already provides strong defaults — `layout: "constrained"`, the `breakpoints` ladder, and `responsiveStyles: false` so Tailwind owns sizing — so you don't need a custom wrapper to get sensible behaviour. But raw `<Picture>` is **not** a free pass. Run through this checklist at every call site:

- **`formats={["avif"]}` and `fallbackFormat="webp"`** — never `formats={["avif","webp"]}` (emits a redundant `<source>`), never JPEG fallbacks (universal WebP support since 2020).
- **`alt` is present** — empty `alt=""` is valid for purely decorative images; missing `alt` entirely is an a11y bug.
- **`loading` is deliberate** — `"eager"` only above-the-fold or for an LCP candidate; `"lazy"` for everything below the fold. Lazy on an above-the-fold image causes pop-in and hurts LCP.
- **`decoding="async"`** — safe everywhere. Only switch to `"sync"` if you've measured a paint stutter.
- **`sizes` is explicit when the slot is known** — split grids, fixed-width panels, cards in a known column, anything LCP-class. The global `image.breakpoints` in `astro.config.mjs` controls *which variants Astro emits*; `sizes` controls *which one the browser picks*. Setting `sizes` is the load-bearing lever for user-fetched bytes; setting `widths` is not. Astro's inferred `sizes` is sensible only for genuinely full-bleed / fluid surfaces.
- **`widths` is explicit only when the global `image.breakpoints` ladder doesn't fit your slot** — two situations qualify:
  1. **Floor:** the slot is smaller than the global floor (currently `640`) and needs smaller candidates generated (avatars, tiny thumbnails). Without explicit `widths`, the smallest candidate in the srcset is 640w and the browser will fetch that even for a 100px slot.
  2. **Ceiling cleanup:** the global ladder runs up to `6016`, so a small editorial panel still triggers emission of 1668/1920/.../6016 variants to dist. Browsers won't fetch them (assuming `sizes` is correct) but build time and dist size grow. Explicit `widths` caps the ceiling.

  For typical cards, panels, and heroes in the 400-2000px range the global ladder is already correct — skip `widths`.
- **Aspect and crop are intentional** — prefer an authored source at the rendered aspect. A different rendered ratio is valid only when `object-cover` preserves the important composition. See the `codex-images` skill when a dedicated source is needed.
- **Comment beside the call site** explaining the rendered slot, when the policy is non-obvious.
- **Promote to a wrapper** if the surface repeats (≥3 call sites with shared policy) or is high-impact. Lift into `Common/Pictures/` and remove the duplication.

### Surface patterns for raw `<Picture>`

When raw `<Picture>` is the right choice, three repeating patterns deserve their own guidance.

### Mobile compaction for supporting photography

Choose a mobile crop by the image's purpose, not its source ratio. Crop-safe, below-the-fold photography may use a shallower mobile frame to reduce scrolling; `16:10` is a useful option, not a universal requirement:

```astro
class="h-auto w-full max-md:aspect-[8/5] max-md:object-cover"
```

From tablet upward, preserve the caller's normal aspect or the source composition. Do not compact heroes/LCP imagery, portraits, diagrams, screenshots, text-bearing images, or editorial compositions that need the full frame. Keep this Tailwind treatment local; do not create a wrapper for the crop toggle alone. Promote a shared picture component only when several consumers share the complete formats, loading, sizing, and aspect contract.

**Cards, thumbnails, and portraits.** Always set a literal `sizes` — these surfaces have known column widths and the browser needs the hint to pick a small variant from the srcset. Only set explicit `widths` if the slot is below the global floor (`640`); otherwise the global ladder handles it. A portrait card displayed at 280px in a column needs `sizes="280px"` so the browser picks 640w from the existing ladder — it does *not* need explicit `widths` to generate sub-640 candidates that wouldn't help anyway. The exception is a true small thumbnail (e.g. an 80px avatar) where you do need `widths={[80, 96, 160, 192]}` to push below the global floor.

**Galleries and lightbox previews.** The visible preview and the lightbox source are separate concerns. The preview should use a `sizes` value for the visible tile; the lightbox can link to the original imported image via `data-lightbox-src={img.src}`. Don't make every preview heavy just because the enlarged lightbox should be high-quality.

**Wide editorial panels.** Use explicit `sizes` describing the panel width at each breakpoint. Slightly generous values are acceptable when the section is image-led and visual sharpness is part of the design. Document that choice beside the call site.

## Auditing picture surfaces

Run `grep -rn "<Picture" src/` and check each direct use against the policy for its surface:

| Surface | Policy |
|---|---|
| Blog cover in the article | `Blog_Cover_Picture`: explicit column-bounded cover `sizes`, `[720, 960, 1280, 1600]` candidates, eager, high priority (LCP). Never replace it with lazy `Post_Img`; keep the blog-cover policy independent from generic design heroes. |
| Blog index thumbnail | `Blog_Row_Thumbnail_Picture`: small thumbnail candidates and a literal thumbnail `sizes`. Throws when the post has no cover. An index scan affordance, not the LCP cover or ordinary prose. |
| Landing or design hero | `Hero_Picture` with explicit `sizes` for the split grid; the first image gets priority. The reference wrapper pattern for new hero surfaces. |
| Gallery preview tile, feature card, team or portrait card, detail portrait, service panel | A direct `<Picture>` with Astro-inferred `sizes` is not enough: set explicit `sizes` for the slot (for split grids use the grid fractions, for example 5fr/7fr). Keep previews lighter than lightbox originals. `widths` only when the slot renders below 640px. |
| Small avatar slot (about 96 to 112px circle) | Explicit `sizes="(min-width: 768px) 112px, 96px"` AND explicit `widths={[96, 112, 192, 224]}`. This is one of the rare floor-violation cases the doc warns about: without small widths the smallest emitted candidate is 640w, about 6x oversampled for a 100px slot. |

## Format choice — AVIF primary, WebP fallback

```astro
<Picture
  src={img}
  formats={["avif"]}
  fallbackFormat="webp"
  alt="..."
/>
```

Why AVIF with a WebP fallback, no JPEG or PNG copies, AVIF and WebP for transparency, and lossless WebP for screenshots: the "Formats and conversion" page of the `web-media` skill. Astro-specific: never write `formats={["avif","webp"]}`, which emits a redundant second `<source>`; `fallbackFormat="webp"` is the Astro 6 pattern.

## Loading attributes

Every `<Picture>` sets `loading` and `decoding` on purpose; the table of the four knobs, why `fetchpriority="high"` goes on exactly one image per page, and why `sizes` and not `widths` decides the bytes are on the "Loading and sizing" page of the `web-media` skill. In Astro syntax:

```astro
{/* LCP candidate: one per page */}
<Picture
  src={heroImg}
  formats={["avif"]}
  fallbackFormat="webp"
  alt={heroAlt}
  loading="eager"
  fetchpriority="high"
  decoding="async"
/>

{/* anything else */}
<Picture
  src={img}
  formats={["avif"]}
  fallbackFormat="webp"
  alt={alt}
  loading="lazy"
  decoding="async"
/>
```

## LCP-critical images

The steps (eager and high priority, a `<link rel="preload" as="image" imagesrcset="..." imagesizes="..." type="image/avif">` in the `<head>`, checking the request in DevTools) are the "Loading and sizing" page of the `web-media` skill. Astro-specific: confirm `image: { layout: "constrained" }` in `astro.config.mjs`, because the right `sizes` attribute is part of an accurate LCP fetch.

## Common mistakes

The general ones (no `alt`, no `sizes`, `fetchpriority="high"` twice, lazy above the fold) are on the "Loading and sizing" page of the `web-media` skill. Astro-specific:

- **`formats={["avif","webp"]}` instead of `formats={["avif"]} fallbackFormat="webp"`.** The former emits two `<source>` blocks where one is redundant.
- **Skipping the build.** `bun run dev` does on-demand transforms and may mask a missing import that fails in production. Run `bun run build` after image work; the output lists every emitted variant.

## `<Image>` for fixed small assets

`<Image>` (singular, no responsive variants) is rare in this codebase. Use it only when an image genuinely doesn't benefit from responsive sizing:

- Small icons that aren't from the Lucide set (see [`icons.md`](./icons.md) — Lucide icons go through `Lucid_<Name>` components, not `<Image>`).
- Fixed-size avatars.
- Decorative graphics ≤ 200px on the longest side.

For everything else — content photography, heroes, editorial panels, cards, thumbnails, anything responsive — use `<Picture>` via one of the four wrappers, or raw `<Picture>` with the checklist above.

---

OG image generation is a separate pipeline (in-repo manifest builder in `src/Scripts/OG_Images/` + external Bun renderer) — it reads from `src/Assets/Imgs/` but does not go through this `<Picture>` pipeline. See [`../Scripts/og_Images.md`](../Scripts/og_Images.md) for that flow.
