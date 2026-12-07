# Drawing rules

How a line drawing is built so that it looks right, shrinks safely and can draw itself. Use it while drawing or editing an SVG, before the shrinking steps of [Making and shrinking](making_And_Shrinking.md). Where a drawing may appear on a page and how it moves is a design question, see the `web-app-quality` skill.

## Why SVG

Use SVG for line art. It is smaller than a lossless raster even before compression, takes its colors from the page, and does not depend on resolution. Measure when in doubt instead of assuming.

## How the line looks

- **About one pixel on screen.** Choose the stroke width so the line looks about 1 CSS pixel at the size the drawing usually appears. The width is in the drawing's own units and scales with the drawing, so it is the viewBox width divided by the shown width in CSS pixels: a viewBox 640 units wide, shown 512 pixels wide, wants a stroke of about 1.25. A drawing shown much smaller than it was drawn needs a heavier stroke, or its line turns hairline.
- **Matching weight.** Drawings that appear together are set side by side and their weights adjusted until they match. A drawing that reads much lighter than its neighbor is the usual miss.
- **In front hides behind.** What passes in front of something hides it: break the lines behind a leaf, a figure or a cup with a small gap on each side, or they show through like a wireframe. To redo a covered line, test points along it in a browser (`isPointInFill`, `isPointInStroke`), drop the covered runs, then drop leftover runs so short that they would float as dashes.
- **A pair reads as one.** Draw one half and mirror it with `<use>` and a flipping transform, so both halves are the same. An ornament in the middle that means nothing goes: the two halves read as a pair without it.
- **Colors from the page.** Inline drawings take their colors from the page's tokens or `currentColor`. A file that must serve both themes on its own carries the light colors in attributes and overrides them for dark in its own style sheet.

## When the drawing will draw itself

A drawing that is drawn on screen like a pen has constraints on the file:

- **One `<path>` per stroke, in drawing order.** A dash pattern restarts on every subpath, so a path that merges several strokes appears all at once. Strokes appear in file order.
- **The file is the only source of geometry.** Stroke lengths are read from the path data, not measured in the browser, so a server render and the browser agree and nothing needs measuring after load.
- **Names for the parts that move.** A part that answers a tap, or is addressed by code, is found by a name (an id or a class) written in the file. The code that looks for the name fails loudly when a file loses it, and the optimizer must not remove it ([Making and shrinking](making_And_Shrinking.md), `cleanupIds`).
- **Optimizer path merging off**, for the same reason.

How long it takes, when it plays and what it does under reduced motion belong to the page, not the file: see the `web-app-quality` skill.
