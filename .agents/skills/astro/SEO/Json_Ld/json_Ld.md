# JSON-LD

Structured data (schema.org markup embedded as JSON-LD) tells search engines and other consumers what each page *is* — a blog post, a person's profile, a local business, a list of FAQs. It powers rich results (rating stars, breadcrumb trails, FAQ accordions, knowledge-graph cards) and is the single highest-leverage SEO investment after the basic head-tag block.

This doc covers the org's JSON-LD pattern: one builder per schema.org type, a shared identity builder reused across types, a dispatcher that picks the default schema set from a single Layout prop, and an `extra_Schemas` escape hatch for per-page additions.

## Where it lives

```
src/Scripts/Astro_Frontmatter/Common/JsonLd/
├── jsonLd_Main.js          # dispatcher: og_Type → default schema set
├── jsonLd_Person.js        # shared identity (or jsonLd_Organization.js for orgs)
├── jsonLd_Article.js       # blog posts
├── jsonLd_Profile.js       # about / CV / team-member pages
├── jsonLd_Website.js       # landing page
├── jsonLd_Breadcrumb.js    # URL-derived BreadcrumbList
├── jsonLd_Faq.js           # FAQPage from frontmatter
└── jsonLd_<Domain>.js      # project-specific (LocalBusiness, MedicalProcedure, Recipe, Product, …)
```

Folder is flat. Each file exports one builder function. Builders are pure: input is a plain object of page facts, output is a plain JS object (or `null` when there's no data) that serialises straight to `JSON.stringify`. No `<script>` tags, no string concatenation — the Layout owns rendering.

## The pattern (read this first)

Every builder follows the same shape:

```js
// jsonLd_<Type>.js
export function build_<Type>_JsonLd({ url, title, description, lang, search_Engine_Img, /* …type-specific */ }) {
  // Return null when the inputs don't justify emitting the schema.
  // The Layout filters nulls so callers can pass conditionals inline.
  if (/* nothing to say */) return null;

  return {
    "@context": "https://schema.org",
    "@type": "<SchemaOrgType>",
    // ...fields
  };
}
```

The Layout collects all schemas (defaults from the dispatcher + `extra_Schemas` from the page), filters nulls, and emits one `<script type="application/ld+json">` per object:

```astro
{[...jsonLd_Schemas, ...extra_Schemas].filter(Boolean).map((schema) => (
  <script type="application/ld+json" set:html={JSON.stringify(schema)} />
))}
```

`set:html` is required — Astro otherwise HTML-escapes the JSON and crawlers can't parse it.

**Protect the final built script from HTML-looking schema text.** FAQ answers
and other human-readable fields may legitimately mention markup such as
`<meta http-equiv=refresh>`. Keep the decoded schema value unchanged, but emit
the opening character as `\u003c` inside the final JSON-LD script. Do this
after the last JSON/HTML minifier: `@swc/html` with `minifyJson: true` decodes
an escape added in the Astro layout back into a literal `<`. See
[`../Scripts/Detail/html_Output_Pipeline.md`](../../Scripts/Detail/html_Output_Pipeline.md#json-ld-safety-after-minification)
for the post-minification boundary.

**Why one builder per type, not one mega-builder.** Each schema.org type has its own required and recommended fields, its own conditional logic (date present → emit `datePublished`; image absent → omit `image`), and its own validation rules in Google's Rich Results Test. Co-locating the rules for one type in one file keeps each builder under 50 lines and the diff for "add `author` to Article" small.

## Dispatcher and identity builder

How `og_Type` picks the default schema set, and the shared identity builder every type reuses: [dispatcher_And_Identity.md](dispatcher_And_Identity.md).

## Catalogue: which schema for which page

| Page kind | `og_Type` | Dispatcher emits | Page may inject via `extra_Schemas` |
|---|---|---|---|
| Landing page | `website` | `WebSite` + identity | `LocalBusiness` (single-location business), `Organization` (multi-location org), `FAQPage` (homepage FAQ section) |
| Blog post | `article` | `Article` + `BreadcrumbList` | `FAQPage` (when post declares `faq.items` in frontmatter), `HowTo` (step-by-step posts) |
| About / CV / team member | `profile` | `ProfilePage` + identity | `FAQPage`, `Course` / `EducationalOccupationalCredential` (CV-style detail) |
| Service / product detail | `website` | `WebSite` + identity | `MedicalProcedure` / `Service` / `Product` (per-page domain schema), `FAQPage`, `Offer` |
| Overview / category page | `website` | `WebSite` + identity | `CollectionPage`, `ItemList` of the collection's entries |
| Legal (imprint, privacy) | `website` | `WebSite` + identity | usually nothing |
| Contact | `website` | `WebSite` + identity | `LocalBusiness` (if separate from homepage), `ContactPoint` |

Don't pre-build schemas for page kinds the project doesn't have. The right list of schemas is "the minimum set Google's Rich Results Test endorses for this page's content type".

## Schema types

One section per type (`WebSite`, `Article`, `ProfilePage`, `BreadcrumbList`, `FAQPage`, domain schemas such as `LocalBusiness`, `MedicalProcedure`, `Product`): [schema_Types.md](schema_Types.md).

## Validation

- **Google Rich Results Test** (`https://search.google.com/test/rich-results`) — paste the page URL, get warnings/errors per schema. Run it after every JSON-LD change.
- **Schema.org Validator** (`https://validator.schema.org/`) — second opinion; catches stricter spec violations Google may ignore.
- **`bun run build && bun run preview`** then view-source on the rendered page — confirms the `<script type="application/ld+json">` block actually emits and the JSON parses.
- **Inspect final `dist/`, not only Astro's pre-minified output** — require every JSON-LD block to parse and require zero raw HTML-like tags inside those blocks. A layout-level escape can be undone later by the HTML minifier.

Common warnings and what they mean:

- "Missing field `image`" — Google wants ImageObject with width/height. Add it.
- "Date is not a valid ISO 8601" — frontmatter date isn't being normalised. Fix the builder.
- "Author missing `url`" — identity builder skipped a field. Fix `build_Person` once; every consumer benefits.
- "Multiple `@type` for same item" — usually a bug; one entity per schema.

## Add a new schema type — checklist

1. Identify the schema.org type (`https://schema.org/<Type>`). Read the required + recommended properties.
2. Run a representative page through Google's Rich Results Test *before* writing anything — confirms Google supports this type for rich results and tells you exactly which properties it wants.
3. Create `jsonLd_<Type>.js`. Pure function, named `build_<Type>_JsonLd`, returning a plain object or `null`.
4. Decide: does *every* page of some kind emit this schema, or only some?
   - **Every page of a kind** → add to the dispatcher (`jsonLd_Main.js`) under a new or existing `og_Type` branch.
   - **Per-page conditional** → leave out of the dispatcher; build in page frontmatter and pass via `extra_Schemas`.
5. If the new schema references identity (author, founder, owner), import `build_Person` / `build_Organization` rather than inlining.
6. If the schema renders human-readable strings (`jobTitle`, `description`, `name` for category labels), pull them from `Multi_Lang_Txts/` keyed by lang.
7. Validate with the Rich Results Test against a real built page.
8. If the schema needs frontmatter data, extend the relevant `schema_<Collection>.ts` to capture that data (see [`../Scripts/content_Schemas.md`](../../Scripts/content_Schemas.md)).

## Anti-patterns

- **JSON-LD that contradicts the visible page.** Schema says `priceCurrency: "EUR"`, page says `$`. Google flags this as deceptive and removes rich results.
- **Hand-authoring JSON-LD in MDX or layouts.** Lose the type safety, lose the shared identity, drift between pages.
- **Inlining identity in every builder.** Pulls 6 files out of sync the moment you change a social-media URL. Always extract to one shared builder.
- **Emitting `null` or `undefined` into the JSON-LD object.** `JSON.stringify` keeps `null`, drops `undefined`. Be intentional: use spread-conditional `...(value && { key: value })` for "omit if missing", or explicit `null` only when the spec says null is meaningful (rare).
- **One mega-script with multiple top-level schemas joined into an array.** Most crawlers accept it, but it's harder to debug — one bad schema breaks the whole block. Emit one `<script>` per object.
- **Using `application/json` instead of `application/ld+json`.** Wrong MIME, crawlers skip it. Always `application/ld+json`.
- **Escaping `<` only in the Astro layout when a later minifier rewrites JSON.** The source looks safe, but the deployed HTML contains the literal character again. Enforce and verify the escape after final JSON minification.
- **Hardcoding the production URL inside builders.** Use `Astro.url`, the `site:` config, or `src/Data/Common/site_Domain`. Hardcoded URLs make local dev advertise production URLs.
