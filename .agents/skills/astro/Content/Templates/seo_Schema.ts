/*
  CANONICAL TEMPLATE - astro skill.

  Copy this file to `src/Scripts/Content_Schemas/schema_Seo.ts` in a project
  that uses content collections. Copy `og_Img_Schema.ts` next to it, then
  compose `build_Seo_Schema(context)` into every collection.

  Why this exists:
  - One schema definition means every collection has the same SEO surface.
  - Missing title, description, OG config, or search-image decision fails the build.
  - Search images use Astro ImageMetadata rather than hardcoded output URLs.
  - OG image copy stays separate from normal SEO copy. Do not reuse page title,
    nav labels, excerpts, or meta descriptions as OG layout content unless the
    operator explicitly approves that coupling.
*/

import { z } from "astro/zod";
import type { SchemaContext } from "astro:content";
import { og_Img_Schema } from "./schema_Og_Img";

export const build_Seo_Schema = ({ image }: SchemaContext) => z.object({

  /*
    Page title. Shown in <title> and used by the head layer for normal
    metadata. Keep it fit for browser tabs and search results.
  */
  title: z.string(),

  /*
    Page description. Shown in <meta name="description"> and the normal OG
    description tag. Keep it fit for search/social metadata.
  */
  description: z.string(),

  /*
    A page must either declare one real, visible representative image or opt
    out explicitly. `image()` resolves a source-relative asset at build time;
    missing and renamed assets fail instead of leaving stale public URLs.

    The image mode should feed both the visible <Picture>/<Image> and JSON-LD.
    It is separate from the generated 1200x630 social card in `og_Img`.
  */
  search_Engine_Img: z.discriminatedUnion(
    "mode",
    [
      z.object({
        mode: z.literal("image"),
        src: image(),
        alt: z.string().min(1),
      }).strict(),
      z.object({
        mode: z.literal("opt_out"),
        reason: z.string().min(12),
      }).strict(),
    ],
    {
      error: 'Unsupported search engine image mode. Expected "image" or "opt_out".',
    },
  ),

  /*
    Required because every generated OG card needs its own stable contract.
    Template choice is normally owned by Data/Og_Img defaults; use
    `template_Override` only for true one-page exceptions. For image-led
    one-page exceptions, pair that override with `image` in the same object.
  */
  og_Img: og_Img_Schema,

}).strict();

export type Seo_Data = z.infer<ReturnType<typeof build_Seo_Schema>>;
