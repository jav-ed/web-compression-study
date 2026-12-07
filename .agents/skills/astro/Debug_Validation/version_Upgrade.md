# Astro version upgrade

An Astro upgrade changes more than the version number: the Node floor, the image and CSS toolchain, and sometimes the font files Astro downloads for you. This page is the check that the upgraded site builds and ships the same output. The method is a before/after comparison, so the baseline has to exist before anything is upgraded.

## Before upgrading

1. Read the changelog between the two versions and list the new features. Decide each one in or out in your task file (the `task` skill: a reminder for the session, not a protocol). A feature is adopted because the project needs it, not because it exists.
2. Build a baseline with the old version, outside `dist/`, and keep its log:

```bash
bunx astro build --outDir Scratch/Audit/dist_<old_version> 2>&1 | tee Scratch/Audit/build_<old_version>.log
```

If the project's `build` script runs generators first, run those the same way for both builds.

## Upgrade the coupled packages together

- `astro`, the `@astrojs/*` integrations and `@astrojs/check`. An integration can move a major version with an Astro minor, so read each one's peer range.
- Node: the `engines.node` field and the CI image must meet Astro's floor (Astro 7.4.1 needs 22.22.0 or newer).
- `sharp`: Astro lists it as an optional dependency (`^0.35.4` on 7.4.1). Pin it in the project so image output stays reproducible.
- `esbuild`, when the config sets `build.cssMinify: "esbuild"`: [HTML output pipeline](../Scripts/Detail/html_Output_Pipeline.md) explains why it must be a direct devDependency.
- `vite`, when the project pins it: keep Astro's Vite major.
- `bun add` writes exact versions; restore the project's range style by hand.

## Compare after upgrading

1. `bun run build`, then `bunx astro check`. Note which errors existed before the upgrade; only new ones belong to it.
2. File lists and sizes: list both builds with the hash segment of each file name masked, then total the bytes by type (fonts, images, JS, CSS, HTML). Explain every file that appears or disappears.
3. HTML: diff both builds with hashes masked. Whitespace and minifier output are noise; anything else needs an explanation.
4. Fonts: the size and axes of every emitted font (the fontkit command in [Sources and licences](../Fonts/sources_And_Licences.md)) and the count of `rel="preload"` links per page type. A provider change can swap the file you receive (extra axes, [Setup](../Fonts/setup.md)).
5. OG cards, if the project generates them: render them again and compare bytes with the previous cards. A different font file changes the layout.
6. Cold-cache timing: delete `node_modules/.astro`, then run `bun run build --timings` (Astro 7.4+). It lists the slowest steps, files and pages; use it before optimizing a slow build, not after guessing.
7. Look at the result: a dev server, then `bun run preview --background`, one page per language including a right-to-left one and the 404 page ([Browser navigation](./browser_Nav.md)).

## Record

Put new commands and flags into the project's setup docs, and the decisions (features adopted, features skipped and why) next to the other technical decisions. Anything the upgrade changed about fonts belongs in the project's font record.
