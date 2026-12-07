# Design — typography roles

Typography strategy is a brand and niche decision. This file documents the general role system. It does not prescribe a universal serif/sans pairing and it does not name exact font families.

For font loading, preloading, Astro Fonts API setup, and semantic CSS variables, use [Fonts](../../Fonts/linker_Fonts.md). For dentist-specific serif/sans guidance, use the Dentist typography page of the `industry-sites` skill.

## Core Principle

Choose fonts by job:

- **Functional clarity:** nav, buttons, forms, tables, filters, cards, metadata, utility controls, technical pages, and dense body text.
- **Emotional/editorial voice:** large hero statements, quote-like moments, major section titles, and other sparse display surfaces.

Most functional surfaces should use the project's cleanest, most legible sans unless the project has a deliberate reason to make body text serif. Display surfaces may use a serif, sans, or another display face depending on the brand register.

## Two Fonts Is A Strategy, Not A Default

A two-font system can work when the roles are strict:

```txt
display/emotional moments -> display role
body/functional UI        -> functional role
```

It fails when the decorative font leaks everywhere:

```txt
nav/buttons/forms/cards/footer -> decorative/display font
```

Do not infer "premium means serif." Some premium brands should stay mostly sans because they need to read technical, precise, architectural, or operational. Other premium brands can use a restrained serif because they need to read warm, human, editorial, or practice-led.

## Role Examples

Dentist premium demo:

- large emotional headings can use a restrained serif
- body, nav, buttons, forms, metadata, cards, and dense sections stay sans
- see the Dentist typography page of the `industry-sites` skill

Technical provider / agency site:

- main identity can stay sans-only
- technical pages, feature rows, pricing, tables, forms, and nav stay sans
- serif, if used, is a rare accent for a quote-like or emotional moment
- the main hero does not become serif unless the project brand explicitly chooses that softer register

Editorial publication:

- body serif may be correct
- UI chrome can still stay sans
- reader settings and prose components must be checked separately

## Implementation Boundary

Components should reference semantic font tokens, not family names:

- `font-primary`
- `font-secondary`
- `font-modern`
- `font-elegant`
- project-specific semantic tokens when the project defines them

Exact family choices and preload choices live in `src/Data/Common/font_Config.js`, font base CSS, and project brand docs. Do not hardcode family names in component markup.

## Readability Floor

Classify text by reading burden, not by its HTML tag or visual position:

| Content role | Default minimum | Tailwind starting point |
|---|---:|---|
| Sentence-length prose, explanations, questions, answers, and action labels | `1rem` / 16px | `text-base` |
| Concise captions, compact metadata, and short language names | `0.875rem` / 14px | `text-sm` |
| Short uppercase labels, step numbers, and terse status markers | `0.75rem` / 12px | `text-xs` |

Treat these as floors, not targets. Increase them when the audience, font,
contrast, line length, or viewing context needs more space. Do not shrink
meaningful copy to preserve a dense layout; change the grid, width, spacing, or
breakpoint.

Treat a full explanatory sentence as prose even when it appears beneath a link,
inside a card, or in a note position. `text-sm` is not a general-purpose
"secondary copy" size.

Use existing Tailwind utilities before arbitrary values. Arbitrary sizes are
appropriate for fluid display headings or a documented special case, not for
creating near-duplicate body sizes such as `0.85rem`, `0.92rem`, and `0.95rem`.

Allow text below `text-xs` only inside a deliberately scaled visual
representation such as a website mock-up or diagram where the tiny text is not
required reading. Make the representation inaccessible with `aria-hidden` or
provide an equivalent accessible description, and leave a short source comment
explaining the exception.

The [AI image disclosure mark](../ai_Image_Labeling.md#typography-and-accessibility) is an explicitly documented scaled annotation with a localized alternative and a small-image cutoff. Its image-relative lettering is a specific exception; do not apply its sizing to ordinary labels, captions, or disclosure prose.

Distinguish a blanket element override from a script-aware token override. Do
not enlarge every label selector globally, but allow a language scope such as
`:lang(ar)` to redefine the existing `--text-xs`, `--text-sm`, and `--text-base`
tokens when browser evidence shows that the chosen script face needs a different
optical scale. Components should keep the same semantic utilities and weights.
See [Arabic rendering](../../Fonts/arabic.md) for the audited pattern.

Do not enforce the floor with a global CSS rule. A global override destroys
deliberate hierarchy and breaks scaled illustrations. Apply the correct utility
at the owning component, then verify computed sizes and wrapping in the browser
at mobile, tablet, and desktop widths.

## Audit Questions

- Does each font have a clear job?
- Does the display font appear only where its emotional/editorial voice is needed?
- Are functional surfaces still legible and calm?
- Does the body font support long reading?
- Does every sentence-length string render at `1rem` or larger?
- Is `text-sm` limited to concise captions or compact metadata?
- Is `text-xs` limited to short labels, numbers, or terse status markers?
- Are sub-`text-xs` exceptions inaccessible or equivalently described and documented?
- Were dense layouts allowed to reflow instead of shrinking their copy?
- Does the site still feel like the intended brand, not just more decorative?
- Are all shipped font roles configured and preloaded through the font pipeline when needed?
