# Loading and sizing

When the browser fetches an image, which file it picks, and the extra steps for the image that decides the Largest Contentful Paint (LCP). These rules are plain HTML and the same on every framework; a framework only changes how you write them down.

## The four knobs

| Knob | Above the fold, the LCP image | Everything else |
|---|---|---|
| `loading` | `eager` | `lazy` |
| `decoding` | `async` (or `sync` only after a measured paint stutter) | `async` |
| `fetchpriority` | `high` | leave out |
| Preload | `<link rel="preload" as="image" ...>` in the `<head>` | none |

```html
<!-- the LCP image: exactly one per page -->
<img src="/img/hero-1280.webp" srcset="/img/hero-640.webp 640w, /img/hero-1280.webp 1280w, /img/hero-1920.webp 1920w"
     sizes="100vw" width="1920" height="1080" alt="..." loading="eager" fetchpriority="high" decoding="async">

<!-- anything else -->
<img src="/img/card-640.webp" srcset="/img/card-320.webp 320w, /img/card-640.webp 640w, /img/card-1280.webp 1280w"
     sizes="(min-width: 1024px) 320px, 100vw" width="1280" height="720" alt="..." loading="lazy" decoding="async">
```

- `fetchpriority="high"` is the biggest single lever for the LCP: without it the browser fetches images behind scripts and stylesheets. Put it on **one** image per page. On several it prioritises nothing.
- `loading="lazy"` on an image above the fold makes it appear late and hurts the LCP. `loading="eager"` everywhere defeats the point of lazy loading.
- `decoding="async"` is safe everywhere and keeps decoding off the main thread.
- Every image has `width` and `height` (or an aspect ratio in CSS) so the layout does not jump when it arrives.

## Which file the browser picks: `sizes`, not widths

`srcset` lists the candidate files and their widths. `sizes` describes how wide the image will be on the page. The browser multiplies the slot width by the screen density and usually takes the smallest candidate that covers it, so **`sizes` decides how many bytes a visitor downloads**; the list of widths only decides what there is to choose from.

- A literal `sizes` is needed wherever the slot is known: a card in a column, a panel in a split grid (use the grid fractions), anything LCP-class. Without `sizes` the browser assumes the image is as wide as the viewport and fetches a large file for a small card.
- The candidates should surround the slot at density 1 and 2. A 320 px card needs files near 320 and 640, not 1920.
- **Floor.** If the smallest candidate is bigger than the slot (a 640 px file for a 100 px avatar), the browser fetches it anyway. Make small widths for small slots (for example 96, 112, 192 and 224 for a 96 to 112 px avatar).
- **Ceiling.** A width ladder that runs far beyond the largest slot only costs build time and output size, because the browser never asks for those files. Cap the ladder at about twice the largest slot.
- One source used at very different sizes (a 1920 px banner and a 200 px thumbnail) needs the small widths too, or the thumbnail pays for the banner.

## The LCP image: extra steps

For the hero or whatever Lighthouse or WebPageTest names as the LCP element:

1. `loading="eager"` and `fetchpriority="high"` on the image.
2. A preload in the `<head>`, so the fetch starts before the HTML reaches the `<img>`:
   `<link rel="preload" as="image" href="..." imagesrcset="..." imagesizes="..." type="image/avif">`. The `imagesrcset` and `imagesizes` must match the image, or the browser downloads two files.
3. Check in DevTools, Performance, the LCP element and its request. If the request starts after the stylesheets, the hints are not taking effect.

## Crops on small screens

Choose a mobile crop by what the image is for, not by its source ratio. Photography below the fold that survives a crop can use a shallower mobile frame to save scrolling, for example in Tailwind `class="h-auto w-full max-md:aspect-[8/5] max-md:object-cover"`. Keep the original ratio from tablet width up. Do not crop heroes and LCP images, portraits, diagrams, screenshots, or anything that carries text. A different ratio is only right when `object-fit: cover` keeps the important part of the picture.

## Common mistakes

- No `alt` attribute at all (see [alt text](alt_Text.md)).
- No `sizes` on an image whose slot is known.
- `fetchpriority="high"` on more than one image.
- `loading="lazy"` on the LCP image, or on anything above the fold.
- A missing `width` and `height`, which makes the page jump.
- Judging by the dev server. Build, then look at the emitted files and the markup of a built page.

## Check a built page

List every image with the file the browser really chose, its natural and displayed width, and its loading hints:

```bash
playwright-cli --raw eval "[...document.images].map(i => [i.currentSrc.split('/').pop(), i.naturalWidth, i.clientWidth, i.loading, i.getAttribute('fetchpriority')].join(' ')).join('\n')"
```

A `naturalWidth` far above twice the `clientWidth` is a file that is too large for its slot. The browser commands themselves are the `playwright-cli` skill.
