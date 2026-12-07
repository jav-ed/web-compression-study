# JSON-LD: schema-type reference

The builder for each schema.org type the org uses: `WebSite`, `Article`, `ProfilePage`, `BreadcrumbList`, `FAQPage` and the domain schemas. Part of the JSON-LD pattern: start at [json_Ld.md](json_Ld.md); the dispatcher and the identity builder are in [dispatcher_And_Identity.md](dispatcher_And_Identity.md).

## Schema-type reference

### `WebSite` — landing page

The landing dispatcher emits `WebSite` plus the identity entity side-by-side (one schema each, not nested). Tells search engines "this is the site, and this is who runs it":

```js
export function build_Website_JsonLd({ url, title, description, lang, search_Engine_Img }) {
  const person = build_Person(lang);
  return [
    {
      "@context": "https://schema.org",
      "@type": "WebSite",
      name: "Site Name",
      url,
      description,
      inLanguage: lang,
      author: person,
    },
    {
      "@context": "https://schema.org",
      ...person,
      description,
      ...(search_Engine_Img && { image: search_Engine_Img }),
    },
  ];
}
```

For sites with internal search, add `potentialAction: { "@type": "SearchAction", target: "https://example.com/search?q={search_term_string}", "query-input": "required name=search_term_string" }` to the `WebSite` block — Google may render a search box directly in the SERP.

### `Article` — blog post

```js
export function build_Article_JsonLd({ url, title, description, lang, search_Engine_Img, date, categories }) {
  const person = build_Person(lang);
  const iso_Date = to_Iso_Date(date);  // DD.MM.YYYY → YYYY-MM-DD

  return [{
    "@context": "https://schema.org",
    "@type": "Article",
    headline: title,
    description,
    url,
    inLanguage: lang,
    author: person,
    publisher: person,
    mainEntityOfPage: { "@type": "WebPage", "@id": url },
    ...(iso_Date && { datePublished: iso_Date }),
    ...(search_Engine_Img && { image: search_Engine_Img }),
    ...(categories?.length && { articleSection: categories.join(", ") }),
  }];
}
```

Notes:

- **Date format.** schema.org expects ISO 8601 (`YYYY-MM-DD` or full datetime). If the project stores dates in any other format in frontmatter, convert at the boundary in the builder, not at the data source — the source format is a content concern, not a schema concern.
- **`search_Engine_Img` becomes schema.org `image`.** Google rewards explicit `width`/`height` in structured data. Pass the fully-typed `ImageObject` through unchanged; do not rebuild it from a URL or substitute `og_Img_Url`.
- **`headline` ≤ 110 chars.** Google clips longer headlines in rich results.
- **`author` vs `publisher`.** For solo sites both point to the same `Person`. For team sites, `author` is the post writer (`Person`), `publisher` is the parent `Organization`.
- **`dateModified`.** Add when the project tracks update dates. Google ranks freshness, so this matters for evergreen posts.

### `ProfilePage` — about / CV / team-member pages

```js
export function build_Profile_JsonLd({ url, title, description, lang, search_Engine_Img }) {
  const person = build_Person(lang);
  const short = lang?.split("-")[0] ?? "en";
  return [{
    "@context": "https://schema.org",
    "@type": "ProfilePage",
    name: title,
    description,
    url,
    inLanguage: lang,
    mainEntity: {
      ...person,
      description,
      knowsAbout: t_Knows_About[short] ?? t_Knows_About["en"],
      ...(search_Engine_Img && { image: search_Engine_Img }),
    },
  }];
}
```

`ProfilePage` wraps the `Person` (or `Organization`) as `mainEntity`. `knowsAbout` is an array of strings or `Thing` references — keep it short and accurate; padding it with everything-and-the-kitchen-sink hurts more than helps.

### `BreadcrumbList` — every non-flat page

Derived from `Astro.url.pathname` — don't hand-author it per page. Builds on the shared `breadcrumb_Chain.ts` utility in `Common/Routing/` (single source of truth for visible breadcrumbs, single back-link components, and this JSON-LD output). The builder calls `build_Breadcrumb_Chain({ pathname, lang, leaf_Title: title })`, then maps the `{ label, href? }[]` output to `ListItem` shape — so visible chrome and structured data can never drift apart, and a new section registered in `route_Slugs.ts` flows everywhere. Output shape:

```js
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  itemListElement: [
    { "@type": "ListItem", position: 1, name: "Home",       item: "https://example.com/" },
    { "@type": "ListItem", position: 2, name: "Blog",       item: "https://example.com/blog/" },
    { "@type": "ListItem", position: 3, name: "Post Title", item: "https://example.com/blog/post-slug/" },
  ],
}
```

Return `null` for pages where breadcrumbs don't make sense (landing page, single-segment flat pages).

### `FAQPage` — frontmatter-driven

```js
export function build_Faq_JsonLd(faq_Items) {
  if (!faq_Items?.length) return null;
  return {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    mainEntity: faq_Items.map(({ q, a }) => ({
      "@type": "Question",
      name: q,
      acceptedAnswer: { "@type": "Answer", text: a },
    })),
  };
}
```

Pages with an `faq.items` block in frontmatter call this in their layout's frontmatter and pass the result via `extra_Schemas`:

```astro
const faq_Schema    = build_Faq_JsonLd(frontmatter.faq?.items);
const extra_Schemas = faq_Schema ? [faq_Schema] : [];
```

The null-return + `Boolean` filter convention means callers don't have to guard the array shape.

**Critical rule:** the FAQ items in the JSON-LD must also appear visibly in the rendered page. Structured data that is not backed by visible content is ineligible for Google rich-result treatment and can create a structured-data policy issue.

Use one source for both consumers: `Post_Layout.astro` builds FAQPage JSON-LD from `frontmatter.faq?.items`, and the shared MDX `<FAQ items={frontmatter.faq?.items} />` component renders those same items visibly. The reference projects ([Reference projects](../../reference_Projects.md)) carry implementations under `src/Components/Mdx/Default/Blocks/FAQ.astro`, registered through `src/Components/Mdx/mdx_Components.ts`.

If the current checkout has FAQ frontmatter or `build_Faq_JsonLd` but lacks the shared renderer, do not declare the data “JSON-LD only” and do not hand-copy a second question-and-answer source into prose. Tell the operator that the renderer is missing and ask to be routed to the reference project (or another repository) that owns the canonical component before continuing.

### Domain schemas — `LocalBusiness`, `MedicalProcedure`, `Product`, `Recipe`, etc.

When the project's content has a domain shape Google recognises, add the matching schema type. Examples:

- **Dentist / dental practice** → `Dentist` (subtype of `LocalBusiness`) on the homepage, `MedicalProcedure` on each service detail page.
- **Restaurant** → `Restaurant` on the homepage, `Menu` / `MenuItem` for menus.
- **E-commerce** → `Product` per product, `Offer` with price.
- **Recipe blog** → `Recipe` per recipe post, with `nutrition`, `cookTime`, `recipeIngredient`.

Same builder pattern — one file per type, pure function returning a plain object, importing the shared identity where it makes sense (e.g. `LocalBusiness.founder` may point to the shared `Person`).

```js
// jsonLd_Local_Business.js — sketched, project-specific
export function build_Local_Business_JsonLd() {
  return {
    "@context": "https://schema.org",
    "@type": "Dentist",
    name: site.practiceName,
    url:   new URL(`${langs_Config.main_Lang}/`, site_Domain).toString(),
    image: new URL("/og-default.jpg", site_Domain).toString(),
    telephone: site.phoneHref,
    address: {
      "@type": "PostalAddress",
      streetAddress:   site.address.street,
      postalCode:      site.address.plz,
      addressLocality: site.address.city,
      addressCountry:  "DE",
    },
    geo: { "@type": "GeoCoordinates", latitude: site.coordinates.lat, longitude: site.coordinates.lng },
    openingHoursSpecification: /* expanded from a human-friendly hours table */,
    areaServed: { "@type": "City", name: site.address.city },
  };
}
```

Source the data from the project's site-config facade (for example `src/Data/Site_Config/site_Config.ts`) or shared infrastructure data so the JSON-LD and the visible footer/contact page stay in sync.
