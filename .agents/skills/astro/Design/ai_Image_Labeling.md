# Design — AI image labeling

Use a shared `ai-image` class to disclose generated imagery consistently. This guide owns the badge's meaning, appearance, and integration contract. The copyable implementation is [ai_Image_Badge.css](ai_Image_Badge.css); [Images](../Assets/image.md) owns picture wrappers and loading, and [Styles](../Styles/folder_Structure.md) owns stylesheet placement.

## Common usage

Add `ai-image` to the image's existing classes through Astro `<Picture>` or a picture wrapper that forwards `class` to its `<img>`. Preserve the consumer's sizing, crop, alt text, and loading policy. The selector requires `picture > img.ai-image`; a class on the outer figure or a standalone `<img>` does not activate it.

```astro
<Hero_Picture
  src={image}
  alt={image_Alt}
  sizes={image_Sizes}
  loading="lazy"
  class="ai-image h-auto w-full"
/>
```

This example is for a supporting image. Keep the existing priority and loading decisions for heroes and LCP images. The existing `<picture>` hosts the pseudo-element, so consumers need no badge markup, icon asset, or browser script.

Mark images whose AI origin is known. Do not label real photographs or infer origin from an image's appearance. Keep the class on small AI thumbnails too: CSS decides whether the rendered image is large enough for the visible mark.

## Appearance and visibility

The shared treatment is a quiet, non-interactive disclosure mark:

| Property | Shared behavior |
|---|---|
| Visible label | `AI` in every language, with left-to-right lettering |
| Position | Physical upper-left, including RTL; inset by `1.5cqi` |
| Shape and backdrop | Circle, transparent background, `0.6cqi` backdrop blur |
| Lettering | White, secondary font role, weight 700 |
| Standard size | Circle `5cqi`; lettering `2cqi` |
| Optional `ai-image-small` | Circle `4cqi`; lettering `1.6cqi`; requires `ai-image` too |
| Small-image cutoff | Hide below `16rem` of the picture's inline size |
| Interaction | `pointer-events: none`; preserve the image/link's existing behavior |

The named `ai-image` container makes these units relative to the displayed picture's width. The cutoff is a container query, not a viewport breakpoint or a source-image pixel test. At a 16px root size, `16rem` is 256px; equality keeps the badge visible. The smaller variant changes proportions, not the cutoff, and should be an intentional composition choice.

White lettering and circular geometry belong to this image-overlay treatment and remain stable across themes. They are not a new palette or radius rule for ordinary page labels or controls. Review contrast against each image's upper-left region; blur alone does not establish readable contrast.

Small unlabeled images may still be AI-generated. Explain that in the site's localized imagery disclosure, with a discoverable link such as the footer. Where a larger rendition exists, mark it too and let its displayed size determine visibility.

## Install and localize

1. Copy [the CSS template](ai_Image_Badge.css) to `src/Styles/Base/ai_Image_Badge.css` and import it once through `Base/base_Main.css`. See [the shared stylesheet chain](../Styles/folder_Structure.md#entry-stylesheet-and-import-chain).
2. Supply the project's `--font-secondary` font role. Keep font selection and loading in the existing [Fonts](../Fonts/linker_Fonts.md) system.
3. Define a full translated disclosure such as `AI-generated` for every published language in `Scripts/Multi_Lang_Txts/Shared/image_Txt.ts`. Run the existing translation-coverage assertion; missing translations must fail with the table name and language, rather than falling back to English.
4. Set the CSS string on the document root using the validated language table. Include independent documents, such as a standalone 404 page, that bypass the regular root layout.

```astro
<html
  lang={bcp_From_Url[lang]}
  dir={dir}
  style={{ "--ai-image-label": JSON.stringify(t_Ai_Generated_Image[lang]) }}
>
```

This is the attribute to add to the existing root; preserve its other attributes. `JSON.stringify()` supplies the quoted string needed by CSS `content`. The template uses `content: "AI" / var(--ai-image-label)` to pair the visible initials with the localized alternative. See [translation tables](../Scripts/multi_Lang_Txts.md) for ownership and coverage validation.

The stylesheet ships through the shared base CSS on every page using that entry. Only marked pictures receive the treatment. This saves repeated markup and runtime JavaScript; it is not conditional or lazy stylesheet loading. Keep the single `@layer components` implementation instead of recreating badge utilities at each call site.

## Typography and accessibility

The badge is an explicitly scaled image annotation. Its `cqi` lettering can fall below the ordinary [typography floor](./Foundations/typography.md#readability-floor); the thumbnail cutoff is not a guarantee of a 12px minimum. Keep this exception confined to the disclosure mark. Explanations, captions, links, and other readable copy retain the normal typography rules.

Keep the image's meaningful alt text. The localized CSS alternative describes AI provenance and does not replace the image description. Verify its exposure in the target browser and assistive technology; a computed pseudo-element string alone is not evidence of a screen-reader announcement. An `aria-hidden` picture also hides its disclosure. When an image needs an individually accessible provenance statement and the pseudo-element cannot supply it, provide the localized statement through the image's semantic description or associated caption.

## Verification and reference

- Verify that wrappers emit a direct `picture > img.ai-image` child and preserve responsive sources, `sizes`, loading, crop, and layout height. The template makes the picture a block with `height: 100%` and inline-size containment; inspect content-sized and constrained slots when adopting it.
- Compare pictures just below, at, and above `16rem`, including different picture widths within the same viewport. Check the optional smaller variant and an unmarked real image.
- Inspect mobile and desktop, light and dark themes, RTL physical placement, localized disclosure, and image-link focus/click behavior. Test contrast and accessibility as described above.
- Build the adopting project and verify its translation coverage. Changes only to this guide do not require an application build.

Reference implementation (see [Reference projects](../reference_Projects.md)): `src/Styles/Base/ai_Image_Badge.css`, `src/Scripts/Multi_Lang_Txts/Shared/image_Txt.ts`, `src/Layouts/Base_Layouts/Init_Layout.astro`, and `src/Components/Pages/Error_404/Error_404_Document.astro`. Its `src/Content/994_AI_Imagery/` content explains the small-image policy. Inspect the current source before updating this shared pattern; project-specific disclosure copy remains with its content owner.
