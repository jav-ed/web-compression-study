// Reusable Zod schema piece for the public URL slug of a content-collection
// entry. Accepts Unicode letters and numbers so native-script URLs remain
// readable, while requiring single hyphens between segments and forbidding
// leading, trailing, or consecutive hyphens.
//
// Apply this to every per-language `slug:` field across every collection.
// Define `url_Slug` once and reuse it in every schema in
// `src/Scripts/Content_Schemas/` — that way every collection enforces the
// same slug grammar and a bad slug fails the build with a clear error.
//
// Where to put this in a new project:
//   - As a sibling of the schema files, e.g. `src/Scripts/Content_Schemas/url_Slug.ts`,
//     imported by every `schema_<Collection>.ts`.
//
// Usage in a schema:
//   import { url_Slug } from "src/Scripts/Content_Schemas/url_Slug";
//   export const blog_Schema = z.object({
//     slug: url_Slug,
//     // ...other fields
//   });
//
// See ../slug_And_Id.md for the full pattern.

import { z } from "astro/zod";

export const url_Slug = z
  .string()
  .regex(
    /^[\p{L}\p{N}]+(?:-[\p{L}\p{N}]+)*$/u,
    "slug must contain Unicode letters or numbers with single hyphens between segments; leading, trailing, and repeated hyphens are not allowed",
  );
