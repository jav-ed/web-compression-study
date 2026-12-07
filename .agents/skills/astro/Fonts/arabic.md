# Arabic Rendering

Arabic needs script-aware font selection, tracking, line-height, and compact-label sizing. The goal is not to impose one Arabic typeface on every project. It is to preserve joined forms and readable hierarchy while letting the project choose between a system face and a bundled font for a real design or content reason.

## Font Strategy

For normal interface, editorial, and business copy, a system Arabic sans stack is usually sufficient. It adds no font payload and lets each operating system use a mature native Arabic face.

Use a dedicated bundled Arabic font only when the design depends on that face or the content has specialist requirements. Qur'anic text is a separate typographic role and must not reuse a normal UI decision without review.

Keep script overrides on semantic font tokens:

```css
:lang(ar) {
  --font-primary: var(--font-sans);
  --font-secondary: var(--font-sans);
}
```

This keeps existing `font-primary` and `font-secondary` utilities reusable. Do not replace font classes across every Arabic component.

## Urdu and Arabic faces

Arabic and Urdu share the Arabic script, so one Arabic-script file can serve both: Noto Naskh Arabic's Arabic subset covers the Arabic block, which holds Urdu's extra letters too, and a `unicode-range` on its `@font-face` makes the browser fetch it only for text in that range. Urdu's traditional face is Nastaliq (taller, needs much more line height: a base around 2); an upright Naskh is the clearer alternative many readers prefer on a screen (a base around 1.7, and a size about 0.95 to match). A site may use Nastaliq for Urdu pages and offer Naskh as a reader's choice, or use Naskh alone for Arabic pages. Register a face that only a reader's choice uses without a preload (see [Setup](setup.md), Preloading), and see the `astro-blog` skill, reader settings for non-Latin scripts, for the per-language face table and the steps to add Arabic.

## Tracking

Arabic joining must remain intact. Neutralize Latin-oriented positive and negative tracking, including arbitrary Tailwind values:

```css
:lang(ar) {
  --tracking-tighter: 0em;
  --tracking-tight: 0em;
  --tracking-wide: 0em;
  --tracking-wider: 0em;
  --tracking-widest: 0em;
}

:lang(ar) [class*="tracking-["] {
  letter-spacing: 0em !important;
}
```

Uppercase utilities do not transform Arabic glyphs, but their companion wide tracking often damages the result. Audit compact labels and eyebrows that combine `uppercase` with `tracking-*`.

## Optical Equivalence

Do not apply one numerical multiplier to every Arabic role. Judge the hierarchy optically against the source-language design:

- Compact and body text may need to be larger because a native Arabic system face becomes dense at Latin-oriented small sizes.
- Large Arabic display text may need to be slightly smaller because its glyphs can carry more visual mass than the Latin display face at the same CSS size.
- Weight belongs to the semantic role. Do not make all Arabic text lighter or bolder to compensate for an incorrect size.

Treat exact values as project evidence. Re-audit them when the Arabic face, fallback stack, audience, or layout changes.

## Line Height and Display Roles

Latin display faces can tolerate compressed heading line-height that clips Arabic ascenders, descenders, or diacritics. Define a small vocabulary of semantic title roles, then override the same role variables for Arabic. Do not create separate landing-page and inner-page size systems, and do not derive visual importance from the `h1`/`h2` tag alone.

```css
@theme {
  --text-display-hero: clamp(3.7rem, 7vw, 6rem);
  --text-display-hero--line-height: 0.91;
  --text-display-section: clamp(2.75rem, 5.5vw, 4.6rem);
  --text-display-section--line-height: 1.02;
}

:lang(ar) {
  --text-display-hero: clamp(3.25rem, 6.2vw, 5.25rem);
  --text-display-hero--line-height: 1.14;
  --text-display-section: clamp(2.5rem, 5vw, 4.2rem);
  --text-display-section--line-height: 1.2;
}
```

The values above are the audited reference example, not universal Arabic constants. Keep max-width, alignment, wrapping, and spacing at the component or page because those depend on the actual translated copy. Import the role stylesheet once through the shared base CSS entry; pages consume role utilities without importing the file again.

Broad Arabic `h1`/`h2` line-height selectors may protect unmigrated pages temporarily. Treat them as compatibility rules and remove them after every relevant heading uses a semantic role.

## Compact and Body Tokens

Do not blindly replace every `text-xs` occurrence. Small text roles include eyebrows, TOC labels, metadata, status labels, numeric markers, and decorative annotations.

If the Latin scale is unreadable in Arabic, override the existing Tailwind tokens once under `:lang(ar)`. Keep the utilities in component markup unchanged so a shared `text-xs` eyebrow remains the same semantic role in every language. The values below are the audited system-font example:

```css
:lang(ar) {
  --text-xs: 1rem;
  --text-xs--line-height: 1.5rem;
  --text-sm: 1.125rem;
  --text-sm--line-height: 1.75rem;
  --text-base: 1.1875rem;
  --text-base--line-height: 1.875rem;
}
```

Do not promote a prominent Arabic eyebrow from `text-xs` to `text-base` merely to enlarge it. The language-scoped token already supplies its optical size while preserving the role distinction and avoiding locale-specific utility exceptions.

## Weight

Inherit each component's semantic weight across languages. A landing eyebrow declared with `font-bold` remains 700 in Arabic; a TOC label or inner-page eyebrow declared at 400, 500, or 600 keeps that weight. Do not add a blanket selector such as `:lang(ar) .text-xs.uppercase { font-weight: 700 }`, because it flattens deliberately different roles and makes Arabic diverge from the shared component system.

When compact Arabic looks both small and heavy, test size and weight together instead of assuming weight is the sole defect. The live comparison included 14px/700, 15px/600, and 16px at several weights. Weight 300 was too faint, 400 was cleanest in isolation, and 700 remained readable at 16px for roles that were already bold. The adopted rule was therefore a larger Arabic token scale with role-owned weights—not a universal Arabic weight override.

## CSS Placement

Keep small script-token and semantic-role overrides in the normal base CSS import chain so Astro and Tailwind process one predictable cascade. A separate locale stylesheet earns its place only when the script gains substantial independent CSS or a conditionally loaded font payload.

## Validation

- Inventory the real roles before changing broad utility combinations such as `text-xs uppercase`.
- Inspect computed font family, size, weight, line-height, and letter-spacing.
- Compare the same semantic role across Arabic and a source-language page at the same viewport.
- Verify that Arabic preserves component-owned weight differences instead of flattening them.
- Compare at least one compact label, body paragraph, display role, and hero eyebrow.
- Check narrow and wide viewports for wrapping, clipping, and horizontal overflow.
- Confirm source-language tokens remain unchanged.
- Inspect Qur'anic or heavily diacritized text separately if the project contains it.

See [Internationalization validation](../Internationalization/validation.md) for the cross-surface browser matrix.
