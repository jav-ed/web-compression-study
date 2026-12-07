# Browser Navigation

Use `playwright-cli` to open, inspect, and screenshot the running site. The site has to be running first: a dev server for source changes, a preview of the production build for output checks.

## Dev server and preview

```bash
bun run dev                                  # port 4321, the default
bun run dev --port 4331 --ignore-lock        # a second server next to a running one (Astro 7.1+)
bun run build && bun run preview --background
bunx astro preview status                    # also: logs, stop
```

- `--ignore-lock` skips the lock file that stops two servers starting in one project. A server started this way is invisible to `astro dev stop`, `status` and `logs`, so stop that process yourself. It works on `astro preview` from 7.3, and it cannot be combined with `--background` or `--force`.
- `--background` starts the preview detached (Astro 7.2+) and returns once it is ready; `astro dev --background` does the same for the dev server. Astro turns it on by itself when it detects an AI agent; set `ASTRO_PREVIEW_BACKGROUND=0` to keep the preview in the foreground.
- Preview serves `dist/`, so run the build first and rebuild after each change.

## Looking at the site

```bash
playwright-cli open http://localhost:4321
playwright-cli goto http://localhost:4321/en/about
playwright-cli snapshot
playwright-cli screenshot --filename=Scratch/Screenshots/<descriptive-name>.png
playwright-cli close
```

**Screenshot rule:** always save to `Scratch/Screenshots/<descriptive-name>.png`.
The `Scratch/` folder is gitignored — use it freely for any working output.
