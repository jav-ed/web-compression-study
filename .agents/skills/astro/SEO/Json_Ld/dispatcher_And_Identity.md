# JSON-LD: dispatcher and identity builder

How the Layout picks the default schema set from `og_Type`, and how the shared identity builder feeds every type. Part of the JSON-LD pattern: start at [json_Ld.md](json_Ld.md) for the pattern, the catalogue and the checklists; the per-type reference is in [schema_Types.md](schema_Types.md).

## The dispatcher: `og_Type`

`jsonLd_Main.js` reads the Layout's `og_Type` prop and returns the default schema set for that page kind:

```js
// jsonLd_Main.js
import { build_Website_JsonLd } from "./jsonLd_Website.js";
import { build_Article_JsonLd } from "./jsonLd_Article.js";
import { build_Profile_JsonLd } from "./jsonLd_Profile.js";
import { build_Breadcrumb_JsonLd } from "./jsonLd_Breadcrumb.js";

export function build_JsonLd({ og_Type, mdx_Info, lang, url, search_Engine_Img }) {
  const shared = {
    url,
    title:       mdx_Info.seo.title,
    description: mdx_Info.seo.description,
    lang:        bcp_From_Url[lang] ?? lang,
    search_Engine_Img,
  };

  let schemas;
  switch (og_Type) {
    case "article":
      schemas = build_Article_JsonLd({ ...shared, date: mdx_Info.date, categories: mdx_Info.categories });
      break;
    case "profile":
      schemas = build_Profile_JsonLd(shared);
      break;
    case "website":
    default:
      schemas = build_Website_JsonLd(shared);
      break;
  }

  const breadcrumb = build_Breadcrumb_JsonLd({ url, lang, title: shared.title });
  if (breadcrumb) schemas.push(breadcrumb);

  return schemas;
}
```

The Layout calls `build_JsonLd({...})` once. One prop on the page (`og_Type="article"`) drives the whole default schema set. Pages that need additional schemas pass them via `extra_Schemas`.

`search_Engine_Img` is an `ImageObject` derived at build time from the mandatory SEO decision. For `mode: "image"`, run Astro `getImage()` against the resolved `ImageMetadata`, make its emitted URL absolute, and include the returned width, height, and frontmatter alt text as `caption`. For `mode: "opt_out"`, pass `null` and omit image fields. Never substitute the generated OG card here just because it exists.

```astro
---
import { getImage } from "astro:assets";

const search_Engine_Img_Config = mdx_Info.seo.search_Engine_Img;

const optimized_Search_Engine_Img = search_Engine_Img_Config.mode === "image"
  ? await getImage({ src: search_Engine_Img_Config.src, format: "webp" })
  : null;

const search_Engine_Img = optimized_Search_Engine_Img && search_Engine_Img_Config.mode === "image" ? {
  "@type": "ImageObject",
  url: new URL(optimized_Search_Engine_Img.src, Astro.url.origin).href,
  width: optimized_Search_Engine_Img.attributes.width,
  height: optimized_Search_Engine_Img.attributes.height,
  caption: search_Engine_Img_Config.alt,
} : null;
---
```

This snippet assumes `mdx_Info.seo` carries the inferred contract from the shared Zod schema shown in [Head tags](../head_Tags.md#the-layouts-prop-contract). Do not replace that contract with ad hoc mode checks here.

The visible page component receives `search_Engine_Img_Config.src` and `search_Engine_Img_Config.alt` directly. Astro may produce a different optimized derivative for `<Picture>` than for `getImage()` because the transforms differ; source ownership is still unified and both outputs fail together if the source moves.

**What goes in the dispatcher vs `extra_Schemas`:**

- **Dispatcher.** Schemas that *every* page of this type should emit — Article on every blog post, ProfilePage on every about/CV page. If the schema can be built from the props the Layout already gets, it belongs in the dispatcher.
- **`extra_Schemas`.** Schemas that depend on per-page data (FAQ items from MDX frontmatter, MedicalProcedure fields from a service collection entry) or appear on only some pages (LocalBusiness on the homepage but not other website pages). Builds in the page's frontmatter, where the data is in scope.

## The shared identity builder

The single most important piece. Every project has one entity that owns the site (a person, an organisation). Build it *once* in `jsonLd_Person.js` or `jsonLd_Organization.js` and import from every other builder that needs to reference it:

```js
// jsonLd_Person.js
import { t_Job_Title } from "@code/Multi_Lang_Txts/Shared/jsonLd_Txt.js";

export function build_Person(lang) {
  const short = lang?.split("-")[0] ?? "en";
  return {
    "@type": "Person",
    name: "Full Name",
    url: "https://example.com",
    jobTitle: t_Job_Title[short] ?? t_Job_Title["en"],
    sameAs: ["https://github.com/...", "https://www.linkedin.com/in/..."],
  };
}
```

```js
// jsonLd_Article.js
import { build_Person } from "./jsonLd_Person.js";

export function build_Article_JsonLd({ url, title, description, lang, search_Engine_Img, date, categories }) {
  const person = build_Person(lang);
  return [{
    "@context": "https://schema.org",
    "@type":    "Article",
    headline:   title,
    author:     person,
    publisher:  person,
    // …
  }];
}
```

If the author identity changes (new role, new social profile, name spelling fix), you change one file — every Article, Profile, Website, ProfilePage, etc. picks it up. Without this discipline, identity facts drift across the JSON-LD corpus and Google's knowledge graph merges duplicates incorrectly.

**Translated fields.** `jobTitle`, `description`, `knowsAbout` — anything the identity exposes in human language — should be a translation table keyed by short lang code, not a hardcoded string. Google requires structured data to *reflect the visible page content*; a German page can't say `jobTitle: "Engineer"` while showing "Ingenieur" in the visible markup.
