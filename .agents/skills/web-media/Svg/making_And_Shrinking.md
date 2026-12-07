# Making and shrinking SVG files

How a drawing becomes the file that ships: drawn, accepted, then shrunk without changing how it looks. Use it when adding or changing a vector drawing, or when a drawing's file is heavier than it should be. How the drawing itself is built (stroke weight, overlaps, drawing on) is [Drawing rules](drawing_Rules.md); how the file goes onto a page is [On the page](on_The_Page.md).

## The method in short

Make the original, view and adapt it until it is accepted, copy it as the new SVG, shrink the new SVG while comparing it with the original, and ship the new one as the optimized SVG.

1. **Make the original.** Draw a readable SVG in a scratch folder that version control ignores. View it large before anything else: a contact sheet with every drawing of the set in light and dark, then the real page in viewport captures at phone and desktop width. Never judge from a stitched full-page capture: a sticky bar breaks the stitch. Adapt it until it is accepted. It is now the original and stays exactly as it is.
2. **Copy it as the new SVG.** The original is never the file that gets optimized.
3. **Shrink the new SVG** in rounds: first an optimizer, then by hand (fewer decimals, relative commands, shorter paths). Settings below.
4. **Compare it with the original after every round.** Render both at half, native and double the display size and compare their alpha masks. Use two renderers when you can (an image library and a real browser), because they antialias differently. Near-zero difference and nothing visible: accept the round and try for more. Anything visible: undo that round and stop there.
5. **Stop** when the file cannot get smaller without a visible difference. The goal is the smallest file that still looks like the original. A hand-written file with whole-number coordinates may have almost nothing left to save (1,028 to 1,025 bytes in one measured case), and saying so is a fine result.
6. **Ship the new SVG as the optimized SVG and delete the original from the tree.** One file per drawing, no duplicates; version history keeps earlier ones. To change a drawing later, restore the original from history (`git log --diff-filter=D -- '*<name>*'` finds a deleted file), redraw it and run the steps again.

Comparison galleries, reports and scripts are disposable. Anything that must last lives in the tree or in the project's docs.

## Optimizer settings

SVGO does most of the shrinking. Two of its defaults break drawings that are drawn on screen or found by code, so switch them off:

```js
// svgo.config.mjs
export default {
	multipass: true,
	plugins: [
		{
			name: "preset-default",
			params: { overrides: { mergePaths: false, cleanupIds: false } },
		},
	],
};
```

```bash
bunx svgo --config svgo.config.mjs -i copy.svg -o shrunk.svg
```

- **`mergePaths: false`.** Merging strokes into one path makes a drawing that draws itself appear all at once (a dash pattern restarts on every subpath, see [Drawing rules](drawing_Rules.md)). It also moves edge pixels when strokes cross: in one measured case merging crossing strokes changed antialiasing by up to 61 of 255. Switch it off for every drawing that will draw on, and for any file where step 4 shows a difference.
- **`cleanupIds: false`.** The default removes every id that nothing inside the file references. Code and style sheets that find a stroke by its id are outside the file, so the names would silently vanish. Tested with svgo 4.0.2: both ids of a two-path file were gone after the default run and kept with this setting.
- A visible difference after any other plugin: switch that plugin off the same way and run again from the copy.

## What the numbers looked like

Files drawn with many decimals typically lost 10 to 35 percent. After compression a drawing of about one kilobyte comes to roughly 0.5 KB, while the same drawing as a transparent lossless raster was six to eighteen times larger at 1x and larger again at 2x. These are size measurements of local files, not a claim about a deployed server. When in doubt, measure the SVG against the raster at the real display size and at 2x, in the formats of [Formats and conversion](../Images/formats_And_Conversion.md).
