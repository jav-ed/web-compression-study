# Scripts/Content_Schemas

`src/Scripts/Content_Schemas/` holds the **Zod schema definitions** for every content collection on the site. Each collection has one clear entry module, plus shared schemas such as `schema_Seo.ts`.

These schemas are imported by `src/content.config.ts` and validated by Astro at build time against the `.mdx` / `.md` files in each collection. A missing or wrongly-typed frontmatter field surfaces as a build error with the file path, which makes this folder the single source of truth for "what frontmatter must a content file have?"

## What lives here

| File | Purpose |
|---|---|
| `schema_<Collection>.ts` | The Zod schema for one content collection (Blog posts, About entries, CV sections, Legal pages, etc.) |
| `schema_Seo.ts` | Shared SEO factory (title, description, required search-image decision, required `og_Img`) — composed into every collection schema |
| `schema_Og_Img.ts` | Reusable OG image copy/template-override schema imported by `schema_Seo.ts` when the project generates OG cards |

Keep small collection schemas flat. Within a schema file, name reusable nested schemas and export inferred types beside their source. If one collection grows into several cohesive schema modules, promote only that collection to a folder with one obvious entry file; do not create a file for every object.

## Internal structure

```
Content_Schemas/
├── schema_Seo.ts             # shared SEO sub-schema
├── schema_Og_Img.ts          # generated OG image copy contract
├── schema_Landing.ts         # landing page collection
├── schema_Blog_Posts.ts      # blog post collection
└── Technical_Quality/        # only when one collection needs several modules
    ├── index.ts              # public collection schema and types
    ├── section_Schema.ts
    └── proof_Schema.ts
```

## Naming

- Files: `schema_<Collection>.ts` — verb-first lowercase (`schema_*`) since the file *describes* a schema rather than being a noun-feature. Use TypeScript (`.ts`) — Zod's inference is the whole point.
- Exports: name the schema `<collection>_Schema` for consistency (`blog_Schema`, `cv_Schema`).
- Keep one public schema entry per collection. Compose it from named nested schemas when consumers need their inferred types or the file becomes difficult to scan.

**Numeric-prefix exception.** One reference project uses files like `schema_Entries_5xx.ts` where the `5xx` encodes the collection's ID range (entries 500–599). This is an *acceptable* numeric prefix because it conveys real information about the collection's scope — the rule against numerics on code files explicitly excepts externally-meaningful identifiers. Don't reach for this pattern unless your project genuinely organises collections by ID range; the default is `schema_<Collection>.ts` without a number.

## Composing with the shared SEO schema

`schema_Seo.ts` defines title, description, the mandatory `search_Engine_Img` decision, and the required `og_Img` contract. `search_Engine_Img` is either `{ mode: "image", src: image(), alt }` or an explicit `{ mode: "opt_out", reason }`; it never accepts a hardcoded emitted URL. The OG sub-schema independently owns social-card copy and templates. The canonical versions are at [`../Content/Templates/seo_Schema.ts`](../Content/Templates/seo_Schema.ts) and [`../Templates/og_Img_Schema.ts`](../Content/Templates/og_Img_Schema.ts).

Give the discriminated union an explicit error message that names every accepted mode. Do not rely on Zod's generic `Invalid input` text: an unsupported value must fail the build with `Expected "image" or "opt_out"`. Export its inferred type for layouts. Validate a manually constructed caller at runtime only when it genuinely bypasses the normal typed and validated path.

Every collection composes it via Zod's object merging:

```ts
// schema_Blog_Posts.ts
import { z } from "astro/zod";
import type { SchemaContext } from "astro:content";
import { build_Seo_Schema } from "./schema_Seo";

export const blog_Schema = (context: SchemaContext) => z.object({
  mdx_Info: z.object({
    seo:      build_Seo_Schema(context),
    title:    z.string(),
    subtitle: z.string().optional(),
    // …
  }),
  draft: z.boolean().default(false),
});

export type Blog_Data = z.infer<ReturnType<typeof blog_Schema>>;
```

The function form is required because Astro only exposes `image()` through `SchemaContext`. Pass the collection schema function directly to `defineCollection`; Astro supplies the context. If a field belongs in the shared SEO contract, add it there once so every collection inherits it.

## What does NOT belong here

| Pattern | Where it goes |
|---|---|
| A function that *reads* content collections (uses `getCollection()`) | `Scripts/Astro_Frontmatter/` — schemas describe the shape; frontmatter helpers query the data |
| The actual content files (`.mdx`, `.md`) | `src/Content/` — schemas describe; content provides the data |
| Translation strings used in content | `Scripts/Multi_Lang_Txts/` — schemas don't hold strings, they validate them |
| Helpers shared between schemas (custom validators, reusable enum lists) | OK to keep inside a schema file if used once; lift to a sibling `_helpers.ts` if used in 2+ schemas |

## Importing

Schemas are imported by `src/content.config.ts`:

```ts
// src/content.config.ts
import { blog_Schema }      from "./Scripts/Content_Schemas/schema_Blog_Posts";
import { landing_Schema }   from "./Scripts/Content_Schemas/schema_Landing";

export const collections = {
  blog:    defineCollection({ schema: blog_Schema }),
  landing: defineCollection({ schema: landing_Schema }),
};
```

Runtime schemas may also be imported by `Astro_Frontmatter/` helpers or other real validation boundaries. Pages and components may use `import type` for exported inferred types; browser code must not pull build-only schema modules into its bundle.

## Add or rename — checklist

1. Give each content collection one clear schema entry, normally `schema_<Collection>.ts`.
2. Name reusable nested schemas and infer exported types from them; do not rewrite the same shape in components.
3. Split a collection into a folder only when several cohesive modules improve navigation.
4. Compose `build_Seo_Schema(context)` into every collection that needs SEO fields.
5. Use `.optional()` for genuinely optional fields and `.default(...)` for sensible defaults.
6. Wire the public entry into `src/content.config.ts` and run `astro check` after contract changes.
