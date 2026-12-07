# Formats and conversion

Which file format an image gets, why, and the commands that make the files. The rule in one line: AVIF with a WebP fallback for photos and illustrations, lossless WebP for screenshots and flat art, SVG for vector art. How a framework makes those files for you is in its own skill (`astro`, `fuma`).

## Which format

| Image | Format | Why |
|---|---|---|
| Photo, illustration, large editorial image | AVIF as the main file, WebP as the fallback | The `astro` skill reports that on the large images of the Astro sites AVIF came out about 7 times smaller than WebP at comparable quality, and its size grows more evenly from one width to the next, which suits a page where the viewport is not known in advance |
| Screenshot, UI, text-heavy or flat-colour art | Lossless WebP | One measured example (a 1280 by 4598 dark UI screenshot, 2026-10-18): PNG 408 KB, lossless WebP 133 KB, AVIF at `-q 45` 123 KB, AVIF at `-q 60` 163 KB, lossy WebP at `-q 80` 186 KB. Lossy WebP lost against lossless on flat colours. After a lossy AVIF look at the text edges |
| Logo, icon, line drawing, schematic diagram | SVG | Stays sharp at any size; never rasterise it. How the files are made and shrunk: [Making and shrinking SVG files](../Svg/making_And_Shrinking.md) |
| Image with transparency | AVIF and WebP | Both carry an alpha channel. Do not reach for PNG |

No JPEG or PNG copies next to the modern formats: WebP has been supported by every browser that matters since 2020, so a third format only doubles the number of files for a fallback nobody uses. In a `<picture>` the AVIF `<source>` comes first and the `<img>` itself points at the WebP file.

## The commands

All three tools are standard on Linux (`cwebp` from libwebp, `avifenc` from libavif, `magick` from ImageMagick). Versions of the 2026-10-18 test: libwebp 1.6.0, libavif 1.3.0.

```bash
# Photo or illustration, final WebP file
cwebp -q 80 -m 6 -mt -sharp_yuv -metadata none in.png -o out.webp

# Screenshot or diagram
cwebp -lossless -z 9 -metadata none in.png -o out.webp

# AVIF
avifenc -q 60 -s 6 -j all in.png out.avif
```

- `-m 6` is the slowest and best compression method, `-mt` and `-j all` use every core, `-sharp_yuv` keeps thin lines and text crisp, `-metadata none` strips EXIF (privacy and a few KB).
- A master that a build step will re-encode later (Astro's Sharp, a Vite image plugin) is encoded twice, so give it `-q 90` instead of 80. Below `-q 80` detailed scenes start to show artefacts.
- Never make a file larger than twice the CSS width of its biggest slot: a 1600 px file is plenty for a 800 px column, the extra pixels are bytes nobody sees.

## Which tool: `cwebp`, with ImageMagick to reshape

`cwebp` is Google's reference WebP encoder with the whole libwebp tuning surface; use it whenever the source already has the right size and shape, which is the usual case. ImageMagick (`magick`) wraps the same library and is the tool for reshaping (resize, crop, strip a colour profile). It is not the tool for the final encode: `-q` does not mean the same quality in the two tools, so compare them by similarity, not by quality number. On one 2400 by 1600 test image `cwebp -q 90` gave 695 KB at a dissimilarity (SSIM, lower is closer) of 0.051, `magick -quality 90` gave 578 KB at 0.062, and `cwebp -q 87` gave 555 KB at 0.059: at matching similarity `cwebp` was about 4% smaller.

When the source needs reshaping, chain the two and encode once, from the reshaped PNG:

```bash
# Wrong aspect: scale until the short side fits, then centre-crop the long side
magick in.png -resize 2400x1800^ -gravity center -extent 2400x1800 -strip tmp.png \
  && cwebp -q 90 -m 6 -mt -sharp_yuv -metadata none tmp.png -o out.webp && rm tmp.png

# Oversized: scale down first (above about 2400 px on the long side is overkill for a master)
magick in.png -resize 2400x -strip tmp.png \
  && cwebp -q 90 -m 6 -mt -sharp_yuv -metadata none tmp.png -o out.webp && rm tmp.png
```

`-gravity center -crop 16:9 +repage` is the shorter form when the image only needs cropping to a ratio, without scaling. When the PNG already has the right size and shape, skip `magick`: an extra round trip buys nothing and can add artefacts.

## By hand or by the build

- **A build step makes the files** (Astro `<Picture>`, a Vite image plugin): keep one high-quality master in the repository and let the build produce AVIF and WebP at several widths. The framework skill says how.
- **No build step for images:** commit the final file, converted once with the commands above, at the largest slot size times two for sharp high-density screens. One file, no `srcset`. Fine for a handful of screenshots; past that, use a build step.
- Social cards (OG images) are WebP too but come from their own tool, see `web-comp-tools`.
