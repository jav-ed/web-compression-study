// Finds the font file behind one font role. Shared by the OG manifest builder
// (src/Scripts/OG_Images) and the Mermaid text measuring (Code/Mermaid): it has no
// Astro dependency and both callers already read src/Data/Common/font_Config.js.
//
// Local roles are read from the path the config names, so they need no build.
// Roles from a downloading provider (Fontsource) are found in Astro's font cache.
// That cache keeps content-hashed file names and Astro never prunes it, so the
// lookup demands exactly one match and fails on leftovers instead of taking the
// first file whose family name fits.

import { existsSync, readdirSync } from "node:fs";
import { join, relative, resolve } from "node:path";
import * as fontkit from "fontkit";

const Astro_Font_Cache = join("node_modules", ".astro", "fonts");

// Returns "./path" relative to project_Root, the form the OG manifest stores.
export function find_Role_Font_File(project_Root, font_Role, weight) {
  const file = font_Role.provider === "local"
    ? find_Local_File(project_Root, font_Role, weight)
    : find_Cached_File(project_Root, font_Role, weight);

  return `./${relative(project_Root, file)}`;
}

function find_Local_File(project_Root, font_Role, weight) {
  const variants = (font_Role.variants ?? []).filter((variant) =>
    variant.style === font_Role.og_Style && covers_Weight(variant.weight, weight));

  if (variants.length !== 1) {
    throw new Error(
      `font_Files: role "${font_Role.role_Key}" (${font_Role.family_Name}) needs exactly one local variant ` +
      `with style "${font_Role.og_Style}" covering weight ${weight}, found ${variants.length}. ` +
      `Check "variants" in src/Data/Common/font_Config.js.`,
    );
  }

  const file_Name = variants[0].src.find((src) => src.endsWith(".woff2"));
  if (!file_Name) {
    throw new Error(`font_Files: the local variant of role "${font_Role.role_Key}" lists no .woff2 file: ${variants[0].src.join(", ")}`);
  }

  const file = resolve(project_Root, file_Name);
  if (!existsSync(file)) {
    throw new Error(`font_Files: local font file of role "${font_Role.role_Key}" not found: ${file}`);
  }

  return file;
}

function find_Cached_File(project_Root, font_Role, weight) {
  const cache_Dir = join(project_Root, Astro_Font_Cache);
  if (!existsSync(cache_Dir)) {
    throw new Error(`font_Files: Astro font cache not found at ${cache_Dir}. Run bun run build once so Astro downloads the fonts.`);
  }

  const matches = readdirSync(cache_Dir)
    .filter((file) => file.endsWith(".woff2"))
    .filter((file) => describes_Role(join(cache_Dir, file), font_Role, weight));

  if (matches.length === 1) return join(cache_Dir, matches[0]);

  const wanted = `${font_Role.family_Name}, style ${font_Role.og_Style}, weight ${weight}`;
  if (matches.length === 0) {
    throw new Error(`font_Files: no cached file for role "${font_Role.role_Key}" (${wanted}) in ${cache_Dir}. Run bun run build once so Astro downloads it.`);
  }

  throw new Error(
    `font_Files: ${matches.length} cached files match role "${font_Role.role_Key}" (${wanted}): ${matches.join(", ")}. ` +
    `Astro never prunes ${cache_Dir}, so leftovers of earlier font settings stay in it: delete the folder and run bun run build again. ` +
    `If the role registers several subsets of one family, this lookup cannot tell them apart: use a local file for that role.`,
  );
}

// Cached names are hashes, so the font's own metadata identifies it. Weight only
// narrows static fonts; a variable font covers its whole range in one file.
function describes_Role(file, font_Role, weight) {
  const font = fontkit.openSync(file);
  const family = String(font.familyName || font.fullName || "").toLowerCase();
  if (!family.startsWith(font_Role.family_Name.toLowerCase())) return false;

  const is_Italic = /italic|oblique/.test(String(font.subfamilyName || "").toLowerCase());
  if (is_Italic !== (font_Role.og_Style === "italic")) return false;

  if (font_Role.weights.some((role_Weight) => is_Range(role_Weight))) return true;
  return font["OS/2"].usWeightClass === weight;
}

function covers_Weight(variant_Weight, weight) {
  const [low, high = low] = String(variant_Weight).trim().split(/\s+/).map(Number);
  return weight >= low && weight <= high;
}

function is_Range(weight) {
  return String(weight).trim().includes(" ");
}
