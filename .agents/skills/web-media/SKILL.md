---
name: web-media
description: "Shared rules for the media of a website: images (formats and conversion, loading and sizing, alt text, the LCP image) and SVG vector art (making and shrinking the files, drawing rules, putting them on a page), on any framework. Use when adding, converting, loading, auditing or describing images, or when making, optimizing or placing an SVG drawing, icon or logo; the wiring of a framework is in its own skill (astro, fuma)."
---

# web-media

The media of a website, its images and its vector drawings, follow the same rules on every framework: which format, how a file is made, when the browser loads it, how many bytes it fetches for a given slot, and what the alt text says. This skill holds those rules once. How a framework wires them (Astro's `<Picture>`, Fumadocs' MDX images with a Vite plugin) is that framework's mechanics and stays in its skill (`astro`, `fuma`), which names this skill for the rules and keeps only its own part. Not here: social cards (OG images) are a tool, see `web-comp-tools`; making AI-generated images (with Codex or a person), their content rules and placing the delivered files are the `codex-images` skill.

## The rules

Check every image of a page against these six. The pages below give the reasons, the numbers and the edge cases.

1. **Format.** Photos and illustrations: AVIF as the main format with WebP as the fallback, and no JPEG or PNG copies next to them. Screenshots, diagrams and other flat art: lossless WebP, which beat lossy AVIF and WebP on a measured screenshot. Transparency: AVIF or WebP, not PNG. Vector art (logos, icons, line drawings, schematic diagrams) stays SVG and is never rasterised; how those files are made is the [SVG](#svg) section.
2. **Size.** The file the browser fetches should have about the pixels of its slot. Make several widths of one image and describe the slot with `sizes`: the `sizes` value, not the list of widths, decides which file is fetched.
3. **Dimensions.** Every `<img>` carries its real `width` and `height`, or the CSS gives it an aspect ratio, so the page does not jump while the image loads.
4. **Loading.** Below the fold: `loading="lazy"` and `decoding="async"`. The one image that is the Largest Contentful Paint (LCP) candidate: `loading="eager"` and `fetchpriority="high"`, on exactly one image of the page. Lazy on an image above the fold makes it pop in and slows the LCP.
5. **Alt text.** Always present. `alt=""` only for a purely decorative image. A meaningful image gets one sentence that says what it shows or why it is on this page.
6. **Audit and build.** Search the source for every image (`<img`, `<picture`, inline `<svg`, image imports and Markdown images) and check each against 1 to 5. Look at the built output: a dev server transforms on demand and hides files that are missing in production.

## SVG

Vector files follow rules 3 to 5 like any image (a reserved slot, an `alt` or a hidden decorative drawing) and have three more of their own:

7. **Make the file by the method.** Draw an original, copy it, shrink the copy in rounds with an optimizer set to keep path boundaries and ids, compare it with the original after every round (alpha masks at half, native and double size), stop at the first visible difference, ship only the optimized file.
8. **Build the drawing for how it is shown.** Stroke weight chosen for the shown size, lines broken behind what passes in front, one path per stroke when it will draw itself, names kept for the parts that move.
9. **Pick inline or image on purpose.** Inline when the page's styles or scripts must reach inside; an image when the art is static and needs nothing from the page. An SVG loaded as an image follows the system light or dark preference, not an app's own theme switch.

Where a drawing may appear and how it moves (placement, drawing on, reduced motion) is a design question for the `web-app-quality` skill.

## Navigation

- [Formats and conversion](Images/formats_And_Conversion.md): which format for which kind of image, why AVIF with a WebP fallback, the measured sizes of one screenshot, the `cwebp` and `avifenc` commands, and when to convert by hand and when a build step should do it. Open it when choosing a format or converting files.
- [Loading and sizing](Images/loading_And_Sizing.md): `loading`, `decoding` and `fetchpriority` by position on the page, `sizes` against widths, small slots, the extra steps for the LCP image (preload), crops on small screens, and the common mistakes. Open it when an image loads late, looks soft, is too heavy, or makes the page jump.
- [Alt text](Images/alt_Text.md): decorative against informative images, how to write the description of a representative editorial image, and keeping `alt` and the structured-data caption equal. Open it when writing or reviewing alt text.
- [Making and shrinking SVG files](Svg/making_And_Shrinking.md): the six-step method from original to shipped file, the optimizer config with what each switch protects, how to compare against the original, and what the savings looked like. Open it when adding, changing or optimizing a drawing.
- [Drawing rules](Svg/drawing_Rules.md): stroke weight for the shown size, lines behind overlaps, mirrored pairs, and what a drawing that draws itself needs in its file. Open it while drawing or editing an SVG.
- [SVG on the page](Svg/on_The_Page.md): inline against image, reserving the slot, decorative against meaningful, serving it compressed, untrusted files. Open it when placing or auditing an SVG.

The framework pages say how to apply the rules: the `astro` skill (`<Picture>`, the picture wrappers, the Astro image config) and the `fuma` skill (images in Fumadocs pages, the Vite image plugin).
