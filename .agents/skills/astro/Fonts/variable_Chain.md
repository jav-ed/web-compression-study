# Font variable chain

How an Astro font becomes a Tailwind token your components use: the two-layer default, the four-layer bridge for runtime switching, and which semantic tokens to reference. Part of the font setup: registering fonts, preloading and weights are in [setup.md](setup.md).

## The chain, from Astro to your components

This section explains the **pattern**, not a specific font palette. Each project picks its own families; the chain shape stays the same. Family names below are placeholders (`<Heading_Font>`, `<Body_Font>`, `<Mono_Font>`) — substitute whatever the project actually registers in `astro.config.mjs`.

The minimal chain has two layers (Astro var → Tailwind `@theme` var), and that is what the current reference projects use. For projects that need to swap fonts at runtime (Reader Settings, see below) or read the font name from JS, extend it to four:

```
--astro_Fnt_<Heading_Font>     Layer 1: injected by Astro <Font /> (runtime, opaque)
       ↓
--fnt_<Heading_Font>           Layer 2: bridge var, set inline in the root Layout.
       ↓                                 Decouples CSS from Astro-specific names.
                                         Also: JS can read this with getPropertyValue.
--font-<heading_font>          Layer 3: Tailwind @theme var (font-specific, rarely used directly)
       ↓
--font-primary                 Layer 4: semantic token — use this everywhere in components
```

**Two-layer (default).** Map the Astro var directly into a Tailwind token. Use when there is no runtime font switching and no JS that reads font names. Generic shape:

```css
/* src/Styles/Base/themes.css */
@theme {
  --font-sans: var(--astro_Fnt_<Body_Font>), system-ui, sans-serif;
}
```

**Four-layer (for runtime switching / JS reads).** Insert a `--fnt_<Family>` bridge var in the root layout, then map the bridge through a font-specific Tailwind var and finally to a semantic token. Generic shape:

```astro
{/* src/layouts/Layout.astro — bridge layer */}
<style set:html={`
  :root {
    --fnt_<Heading_Font>:  var(--astro_Fnt_<Heading_Font>);
    --fnt_<Body_Font>:     var(--astro_Fnt_<Body_Font>);
    --fnt_<Mono_Font>:     var(--astro_Fnt_<Mono_Font>);
  }
`} />
```

```css
/* src/Styles/Base/fonts.css */
@theme {
  --font-<heading_font>:  var(--fnt_<Heading_Font>);
  --font-<body_font>:     var(--fnt_<Body_Font>);
  --font-mono:            var(--fnt_<Mono_Font>);

  --font-primary:         var(--fnt_<Heading_Font>);  /* mapping is project-defined */
  --font-secondary:       var(--fnt_<Body_Font>);     /* mapping is project-defined */
}
```

The semantic-to-actual mapping (`--font-primary` → which family) is **each project's design choice**. A monochrome-typography project might map both `--font-primary` and `--font-secondary` to the same family. An editorial project might map primary to a display serif, secondary to a humanist sans. The skill doesn't prescribe; it just says: components reference semantic tokens, and the mapping lives in one stylesheet so swapping is one edit.

The bridge layer earns its complexity in four cases:

1. **Keeping `@theme` clean of Astro internals.** The bridge gives Tailwind a stable name to map (`var(--fnt_<Family>)`), so the `@theme` block never references `--astro_Fnt_*` directly. Astro is then free to rename its injected var across versions without forcing a rewrite of the Tailwind token layer. This is also the lever that makes Tailwind the preferred API for component authors (next section).
2. **A runtime font switcher** (e.g. Reader Settings) needs a stable name to override on `:root`. Overriding the Astro var directly is fragile; the bridge is stable across Astro versions.
3. **JS that extracts a font name** for a third-party API — e.g. drawing to canvas, configuring a charting library, feeding a runtime diagram lib. `getComputedStyle().getPropertyValue('--font-primary')` returns the raw string `var(--fnt_<Heading_Font>)`, not the resolved font name, because `getPropertyValue` does not follow `var()` chains. The bridge var resolves to an actual string Astro injected, which JS can use directly.
4. **Changing the typography palette without touching every component** — components reference `--font-primary` (semantic) only; the mapping from semantic to actual font lives in one stylesheet.

CSS-only consumption (Tailwind utilities, hand-written `var(--font-primary)`) is unaffected by the chain depth — the browser resolves the chain when applying styles.

## Semantic tokens — what to reference in components

When the four-layer chain is in place, the semantic tokens are the only names that should appear in component markup or stylesheets. Don't reference `--font-<specific_family>` or `--astro_Fnt_*` directly outside the entry stylesheet — that hard-codes the typography choice into the component and defeats the swap-in-one-place property.

| Token | Role | Project decides |
|---|---|---|
| `--font-primary` | Headings, display titles, editorial accents | Which family fills the role |
| `--font-secondary` | Body copy, UI chrome, navigation | Which family fills the role |
| `--font-mono` | Code blocks (usually emitted by Expressive Code, not set by hand) | Which mono family |
| `--font-<script>` | Script-specific (e.g. `--font-al_qalam` for Qur'anic Arabic) | Add tokens when a script needs its own face |
| `--font-modern` | Reader Settings Modern slot | Fixed category: sans-serif. Which sans face feeds it is routed in `fonts_Base.css`. |
| `--font-elegant` | Reader Settings Elegant slot | Fixed category: serif. Which serif face feeds it is routed in `fonts_Base.css`. |
| `--font-precise` | Reader Settings Precise slot | Fixed category: monospace. Which mono face feeds it is routed in `fonts_Base.css`. |

The set of semantic tokens is also project-defined; primary/secondary/mono is a reasonable baseline but a project can add `--font-display`, `--font-quote`, etc. when the design calls for more roles.

The three reader-settings slot tokens (the panel is in the `astro-blog` skill) are a separate concern: their identity (slot=category) is fixed across projects, and only the wiring from slot to physical face varies. See [`bootstrap.md`](./bootstrap.md) for the slot-routing rules.

The default `html { font-family: var(--font-secondary), ...; }` rule in `src/Styles/Base/` makes `--font-secondary` the inherited base — body copy needs no explicit class.

### Prefer Tailwind utilities over raw `var()` in components

Each semantic token in `@theme` automatically becomes a Tailwind utility class — `--font-primary` → `font-primary`, `--font-secondary` → `font-secondary`, `--font-mono` → `font-mono`, etc. **In component markup and component-scoped styles, always reach for the utility class first**:

```astro
{/* Good — reads like every other token in the codebase */}
<h1 class="font-primary">…</h1>
<p class="font-secondary">…</p>

{/* Avoid — works, but is heavier and breaks the local convention */}
<h1 style="font-family: var(--font-primary)">…</h1>
```

The utility-first preference is org-wide for the same reason it applies to colors (`bg-primary`, not `style="background: var(--primary)"`) and spacing (`gap-4`, not `style="gap: 1rem"`): one token vocabulary, one place to grep, one IDE autocomplete surface, and dark-mode / responsive / state variants come for free.

Raw `var(--font-…)` is reserved for entry-stylesheet rules (e.g. the global `html { font-family: var(--font-secondary), …; }` in `Base/`) and a small number of utility-class-unfriendly spots like the `font-family` value inside an `@font-face` rule.
