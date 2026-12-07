# Reference projects

The patterns of this skill were taken from real Astro projects. Every other page of the skill says "a reference project" and names none, so the skill stays usable in a repository that has none of them. This page is the one place that says which project backs which pattern, and the rules for using a project as evidence.

## Which project backs what

| Project | Role | Evidence for |
|---|---|---|
| Jav_Web (`01_Jav_Web`, the javedab.com site) | Pattern source, the oldest. Still carries a few numeric prefixes (`1_Images/`, `0_Base/`, `2_Pages/`, `schema_Entries_5xx.ts`) that newer projects dropped | Blog internals (docs in its `Project_Manag/Docs/Architecture/Blog/`), the `prose_Style.css` heading scale, TOC progress bar and CV language rings (SVG paths written by JS), `Icon_Registry/`, routing helpers (`route_Slugs.ts`, `per_Lang_Slug.ts` with `attach_Sister_Info`), the generated collections catalog (`Architecture/Content_Collections/content_Collections_Catalog.md`), `posts_Main.css` re-importing page styles, `Assets/Fonts/Quran/`, the `Blog/` and `Overview/` folders of `Utils/`, the `Common/helper.js` file that mixes concerns, and the `000_Landing_Page` collection that still has the pre-migration shape (every other collection moved on 2026-05-18) |
| Partner (`09_Previews/Partner`) | Current convention: no numeric prefixes, `Imgs` instead of `Images` | Folder layout of `Assets/` and `Styles/`, the 11-entry picture width list, cover and inline-image policy (`post_Img`, `post_Covers`), the Zod schema patterns, the WebP OG output, the CJK card font, the flat-language-siblings content layout, the site-config facade `src/Data/Site_Config/site_Config.ts` |
| Zetun Web (`01_Zetun_Web`) | Shared blog components and Arabic typography | The `FAQ.astro` renderer (`src/Components/Mdx/Default/Blocks/FAQ.astro`, `src/Components/Mdx/mdx_Components.ts`, `src/Layouts/Posts/Post_Layout.astro`; Jav_Web has the same three files), the audited Arabic type scale and size/weight comparison, the Astro 7 build check of 2026-07-03 |
| Voice | Font setup | `astro.config.mjs` with both font providers in one config (Fontsource plus a local face), the weight preload choice in `Layout.astro` |
| Rishta Web | AI image labeling | `src/Styles/Base/ai_Image_Badge.css`, `src/Scripts/Multi_Lang_Txts/Shared/image_Txt.ts`, `src/Layouts/Base_Layouts/Init_Layout.astro`, `src/Components/Pages/Error_404/Error_404_Document.astro` and its `src/Content/994_AI_Imagery/` entries |
| Presence | Sibling fork of the same family | No pattern of this skill cites it yet |

Tenant and customer state is outside every Astro repository. For Partner, per-tenant configuration lives in the sibling customer-config repository `07_Customers/`, the backend form configuration in `05_Contact_Form/Project_Manag/Docs/Setup/`, and Partner's own `tenant_Config/<TenantID>/` is local-development wiring to that backend, not the source of truth.

## Using a project as evidence

Treat these projects as evidence sources, not as universal project state. Before writing or changing skill guidance based on a component being absent, unused, removed, or canonical:

1. Inspect the current checkout with `rg`.
2. Inspect its Git history for the exact path or symbol.
3. Inspect the named reference repository when the claim depends on that repository.

An artifact missing from one checkout means only that it is missing there. Never convert absence into "removed", "unused", or "not part of the pattern" without history and caller evidence.

If a documented pattern depends on a reusable component or implementation that is not available in the current checkout, stop and tell the operator exactly what is missing. Ask the operator to route you to the reference repository or another checkout that owns the implementation. Do not invent a substitute, weaken the documented contract, or rewrite the shared skill around the incomplete checkout.
