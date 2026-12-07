# Design — spacing

Rules for reusable page-level spacing roles. This file governs visual purpose;
[Styles/tokens.md](../../Styles/tokens.md#semantic-spacing-roles) owns the CSS and
Tailwind mechanics.

## When spacing deserves a role

Create a shared role when the same chapter-level relationship appears across
multiple real sections or pages. Keep an unexplained one-off value visible until
an audit proves that it belongs to a reusable rhythm.

Do not turn every historical `clamp()` into a token. Shared roles are for macro
page rhythm, not component-internal padding, grid gaps, media composition, or
motion geometry.

## Illustrative vocabulary

Role names are examples, not a required scale:

| Example role | Visual job |
|---|---|
| `section-compact` | Dense supporting chapters or adjoining edges within one argument |
| `section` | Ordinary content chapters subordinate to the hero |
| `section-display` | Intentionally prominent editorial or closing moments |

Projects choose their own names and values after comparing their real layouts.
This skill does not prescribe measurements.

## Adjacent sections

Inspect the combined gap across a boundary. Two sections with independent full
top and bottom padding can create an accidental pause even when each value looks
reasonable alone.

Use directional roles such as `pt-*` and `pb-*` when connected sections need a
controlled hand-off. Preserve a strong divider only when the content truly
starts a new chapter.

## Keep composition-specific spacing local

Heroes, unusual editorial compositions, animation geometry, and compact cards
may need local spacing. Promote those values only after the same visual job is
demonstrated elsewhere.

Verify the resulting rhythm at desktop, tablet, and mobile widths. For
multilingual pages, also inspect supported scripts and RTL because wrapping can
change the perceived space even when the CSS value is unchanged.
