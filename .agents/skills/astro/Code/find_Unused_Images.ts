import { access, readdir, readFile, stat } from "node:fs/promises";
import { dirname, extname, join, relative, resolve, sep } from "node:path";

// Run from the Astro project root so this skill helper works across projects.
const Project_Root = resolve(process.cwd());
const Src_Root = join(Project_Root, "src");
const Required_Project_Files = [join(Project_Root, "tsconfig.json")];
const Optional_Scan_Roots = [join(Project_Root, "Code")];
const Root_Source_Files = [
  join(Project_Root, "astro.config.mjs"),
  join(Project_Root, "ec.config.mjs"),
];

const Image_Extensions = new Set([
  ".avif",
  ".gif",
  ".jpeg",
  ".jpg",
  ".png",
  ".svg",
  ".webp",
]);
const Text_Source_Extensions = new Set([
  ".astro",
  ".css",
  ".html",
  ".js",
  ".jsx",
  ".json",
  ".md",
  ".mdx",
  ".mjs",
  ".scss",
  ".svg",
  ".ts",
  ".tsx",
  ".vue",
  ".yaml",
  ".yml",
]);

const Static_Image_Reference_Pattern = /(?:@[\w-]+\/|@\/|src\/|\.\.?\/)[^\s"'`(){}\[\],;<>]+?\.(?:avif|gif|jpe?g|png|svg|webp)(?:[?#][^\s"'`(){}\[\],;<>]*)?/gi;
const Image_Glob_Pattern = /import\.meta\.glob(?:<[\s\S]*?>)?\s*\(\s*(["'`])([^"'`]+)\1/g;

interface Alias_Role {
  prefix: string;
  target_Base: string;
}

// This is a source-reference audit, not a route-reachability analysis. An
// image imported only by an unreachable component still counts as referenced.
// The command reports review candidates and never deletes files.
async function main() {
  await assert_Project_Root();

  const image_Paths = (await collect_Files(Src_Root))
    .filter((path) => Image_Extensions.has(extname(path).toLowerCase()))
    .sort();
  const source_Paths = await collect_Source_Paths();
  const alias_Roles = await load_Alias_Roles();
  const image_Path_Set = new Set(image_Paths);
  const referenced_Image_Paths = new Set<string>();

  for (const source_Path of source_Paths) {
    const source_Text = await readFile(source_Path, "utf8");
    assert_No_Image_Globs(source_Path, source_Text);

    // Path-like matching covers imports, CSS url() values, Markdown links, and
    // unquoted Astro content frontmatter without maintaining separate parsers.
    for (const match of source_Text.matchAll(Static_Image_Reference_Pattern)) {
      const resolved_Path = resolve_Image_Reference({
        reference: match[0],
        source_Path,
        alias_Roles,
      });

      if (!resolved_Path || !is_Within_Directory(resolved_Path, Src_Root)) continue;

      if (!image_Path_Set.has(resolved_Path)) {
        throw new Error(
          `[Asset_Audit] ${format_Path(source_Path)} references missing source image ` +
          `"${format_Path(resolved_Path)}" through "${match[0]}". Fix the source ` +
          `reference before trusting the unused-image report.`,
        );
      }

      referenced_Image_Paths.add(resolved_Path);
    }
  }

  const unused_Image_Paths = image_Paths.filter(
    (path) => !referenced_Image_Paths.has(path),
  );

  console.log(
    `[Asset_Audit] Scanned ${image_Paths.length} source images and ` +
    `${source_Paths.length} runtime source files.`,
  );

  if (unused_Image_Paths.length === 0) {
    console.log("[Asset_Audit] No unreferenced source images found.");
    return;
  }

  console.log(
    `[Asset_Audit] Found ${unused_Image_Paths.length} unused-image candidate(s):`,
  );
  for (const path of unused_Image_Paths) console.log(`  - ${format_Path(path)}`);
  console.log(
    "[Asset_Audit] Review these candidates before deletion. This command never modifies files.",
  );
}

async function assert_Project_Root() {
  const src_Stats = await read_Required_Path(Src_Root, "directory");
  if (!src_Stats.isDirectory()) {
    throw new Error(
      `[Asset_Audit] Expected "${Src_Root}" to be a directory. Run this helper ` +
      "from an Astro project root containing src/ and tsconfig.json.",
    );
  }

  for (const path of Required_Project_Files) {
    const file_Stats = await read_Required_Path(path, "file");
    if (!file_Stats.isFile()) {
      throw new Error(
        `[Asset_Audit] Expected "${path}" to be a regular file. Run this helper ` +
        "from an Astro project root containing src/ and tsconfig.json.",
      );
    }
  }
}

async function read_Required_Path(path: string, expected_Kind: string) {
  try {
    return await stat(path);
  } catch (error) {
    throw new Error(
      `[Asset_Audit] Cannot read required ${expected_Kind} "${path}". Run this ` +
      "helper from an Astro project root containing src/ and tsconfig.json.",
      { cause: error },
    );
  }
}

async function collect_Source_Paths() {
  const scan_Roots = [Src_Root];

  for (const root of Optional_Scan_Roots) {
    if (await path_Exists(root)) scan_Roots.push(root);
  }

  const source_Paths: string[] = [];
  for (const root of scan_Roots) {
    for (const path of await collect_Files(root)) {
      if (Text_Source_Extensions.has(extname(path).toLowerCase())) {
        source_Paths.push(path);
      }
    }
  }

  for (const path of Root_Source_Files) {
    if (await path_Exists(path)) source_Paths.push(path);
  }

  return [...new Set(source_Paths)].sort();
}

async function collect_Files(directory: string): Promise<string[]> {
  const entries = await readdir(directory, { withFileTypes: true });
  const files: string[] = [];

  for (const entry of entries) {
    const path = join(directory, entry.name);

    if (entry.isDirectory()) {
      files.push(...await collect_Files(path));
      continue;
    }

    if (!entry.isFile()) {
      throw new Error(
        `[Asset_Audit] Unsupported filesystem entry "${format_Path(path)}". ` +
        "The audit accepts regular files and directories only so linked or special " +
        "files cannot silently escape its source boundary.",
      );
    }

    files.push(path);
  }

  return files;
}

async function load_Alias_Roles(): Promise<Alias_Role[]> {
  const tsconfig_Path = join(Project_Root, "tsconfig.json");
  const tsconfig = JSON.parse(await readFile(tsconfig_Path, "utf8")) as {
    compilerOptions?: {
      paths?: Record<string, string[]>;
    };
  };
  const paths = tsconfig.compilerOptions?.paths;

  if (!paths) {
    throw new Error(
      `[Asset_Audit] ${format_Path(tsconfig_Path)} has no compilerOptions.paths. ` +
      "Alias resolution is required before source-image references can be audited safely.",
    );
  }

  return Object.entries(paths).map(([alias, targets]) => {
    if (!alias.endsWith("/*") || targets.length !== 1 || !targets[0]?.endsWith("/*")) {
      throw new Error(
        `[Asset_Audit] Unsupported tsconfig alias "${alias}". Expected exactly one ` +
        "wildcard target such as \"src/Assets/*\" so image paths resolve unambiguously.",
      );
    }

    return {
      prefix: alias.slice(0, -1),
      target_Base: resolve(Project_Root, targets[0].slice(0, -1)),
    };
  }).sort((a, b) => b.prefix.length - a.prefix.length);
}

function resolve_Image_Reference({
  reference,
  source_Path,
  alias_Roles,
}: {
  reference: string;
  source_Path: string;
  alias_Roles: Alias_Role[];
}) {
  const clean_Reference = reference.split(/[?#]/, 1)[0];
  if (!clean_Reference) return null;

  if (clean_Reference.startsWith("src/")) {
    return resolve(Project_Root, clean_Reference);
  }

  if (clean_Reference.startsWith("./") || clean_Reference.startsWith("../")) {
    return resolve(dirname(source_Path), clean_Reference);
  }

  const alias_Role = alias_Roles.find(({ prefix }) =>
    clean_Reference.startsWith(prefix)
  );
  if (!alias_Role) return null;

  return resolve(
    alias_Role.target_Base,
    clean_Reference.slice(alias_Role.prefix.length),
  );
}

// A glob can reference files without naming them. Fail loudly instead of
// producing false unused candidates until the audit explicitly expands it.
function assert_No_Image_Globs(source_Path: string, source_Text: string) {
  for (const match of source_Text.matchAll(Image_Glob_Pattern)) {
    const glob = match[2];
    if (!glob || !/\.(?:avif|gif|jpe?g|png|svg|webp)|\{[^}]*\b(?:avif|gif|jpe?g|png|svg|webp)\b[^}]*\}/i.test(glob)) {
      continue;
    }

    throw new Error(
      `[Asset_Audit] ${format_Path(source_Path)} uses unsupported image glob ` +
      `"${glob}". Add explicit glob expansion to the audit before relying on ` +
      "its result; silently treating matched files as unused would be unsafe.",
    );
  }
}

function is_Within_Directory(path: string, directory: string) {
  const relative_Path = relative(directory, path);
  return relative_Path === "" || (
    !relative_Path.startsWith(`..${sep}`)
    && relative_Path !== ".."
    && !relative_Path.startsWith(sep)
  );
}

function format_Path(path: string) {
  return relative(Project_Root, path).split(sep).join("/");
}

async function path_Exists(path: string) {
  try {
    await access(path);
    return true;
  } catch (error) {
    if (is_Node_Error(error) && error.code === "ENOENT") return false;

    throw new Error(
      `[Asset_Audit] Cannot inspect optional path "${path}".`,
      { cause: error },
    );
  }
}

function is_Node_Error(error: unknown): error is NodeJS.ErrnoException {
  return error instanceof Error && "code" in error;
}

main().catch((error: unknown) => {
  console.error(error instanceof Error ? error.stack : error);
  process.exitCode = 1;
});
