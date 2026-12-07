# Internationalization: Direction and Layout

Direction is document metadata with component-level consequences. Declare it once for every known language, require it at the layout boundary, emit it on `<html>`, and build components with logical geometry so most RTL behavior follows automatically.

## Direction Pipeline

```text
language registry
  -> language metadata table
  -> page or post layout hard check
  -> root layout
  -> <html lang="..." dir="ltr|rtl">
  -> Tailwind rtl variants and CSS :dir(rtl)
```

```ts
export const text_Directions: Record<string, "ltr" | "rtl"> = {
  en: "ltr",
  ar: "rtl",
  ur: "rtl",
};

const dir = text_Directions[lang];
if (!dir) throw new Error(`Page_Layout: missing text direction for lang "${lang}"`);
```

Never default an unknown language to `ltr`. That hides an incomplete registry and produces a visually plausible but incorrect page.

## Prefer Logical Geometry

Use logical Tailwind utilities and CSS properties wherever the relationship is semantic:

| Physical assumption | Direction-aware form |
|---|---|
| `left-*` or `right-*` for reading-edge placement | `start-*` or `end-*` |
| `ml-*` or `mr-*` | `ms-*` or `me-*` |
| `pl-*` or `pr-*` | `ps-*` or `pe-*` |
| `text-left` or `text-right` | `text-start` or `text-end` |
| `left` in authored CSS | `inset-inline-start` |
| left padding in authored CSS | `padding-inline-start` |

Logical properties solve direction-sensitive alignment, indentation, and reading-edge placement. They do not automatically fix a physical composition offset.

## Physical Transforms Still Need Mirroring

A transform such as `translate-x-[4rem]` is physical. If it pushes an LTR rail away from the article, RTL must reverse the sign:

```astro
<aside class="xl:translate-x-[4rem] xl:rtl:-translate-x-[4rem]">
  <!-- The physical rail offset mirrors away from the article in RTL. -->
</aside>
```

Use a short comment when the mirrored value exists for a compositional reason that is not obvious from the class list.

## Directional Icons and Motion

Icons that communicate inline progression must mirror in RTL. Decorative, universal, or physically fixed icons usually must not.

```astro
<Lucid_Arrow_Right
  class="rtl:-scale-x-100 transition-transform group-hover:translate-x-1 rtl:group-hover:-translate-x-1"
  aria-hidden="true"
/>
```

Mirror both the resting icon and its motion. Mirroring only the glyph while leaving hover motion unchanged makes the icon move backward.

Do not mirror:

- up and down arrows;
- play, pause, search, close, or settings icons;
- logos and branded marks;
- charts or maps whose physical axes carry meaning.

See [Design icons](../Design/Interaction/icons.md) for semantic icon choice and [Design links](../Design/Interaction/links.md) for link treatments.

## Mixed-Direction Islands

An RTL page can contain values whose internal order must remain LTR:

```astro
<span dir="ltr">info@example.com</span>
<span dir="ltr">+49 123 456789</span>
<div dir="ltr" data-chart-root></div>
```

Use `dir="auto"` when the value can arrive in different scripts and the browser should infer direction from its first strong character:

```astro
<span dir="auto">{language.label}</span>
```

Keep the island as narrow as possible. Do not set an entire card to LTR merely because one email address appears inside it.

## Component Review Checklist

- Does the component inherit direction from `<html>` instead of accepting redundant direction props?
- Are spacing, alignment, absolute positioning, and indentation logical?
- Are remaining `left`, `right`, and `translate-x` values truly physical?
- Do inline-progression icons and their motion mirror together?
- Are phone, email, code, chart, or mixed-script values isolated appropriately?
- Does focus order still follow DOM order?
- Is there horizontal overflow at narrow RTL viewports?

