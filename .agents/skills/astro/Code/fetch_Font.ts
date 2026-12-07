import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { copyFile, mkdir, mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { basename, extname, join, relative, resolve } from "node:path";

// Gets one font file for a `fontProviders.local()` entry, once, as WOFF2, with
// its licence text beside it, and prints the line for the project's font record.
// Run from the Astro project root; --out is relative to it.
//
//   bun fetch_Font.ts fontsource <id> --version <x.y.z|latest> --out <dir> --name <File_Name>
//       [--axis wght] [--subset latin] [--style normal] [--static --weight 400] [--force]
//   bun fetch_Font.ts convert <font.ttf|font.otf> --out <dir> --name <File_Name> [--force]

const Project_Root = resolve(process.cwd());
const Woff2_Magic = "wOF2";
const Value_Options = new Set(["version", "out", "name", "axis", "subset", "style", "weight"]);
const Flag_Options = new Set(["static", "force"]);

interface Options {
  values: Map<string, string>;
  flags: Set<string>;
}

interface Font_Facts {
  familyName: string;
  version: string;
  variationAxes?: Record<string, unknown>;
  getName(key: string): string | null;
}

interface Font_Record {
  file_Path: string;
  source: string;
  licence: string;
  licence_File: string | null;
}

async function main() {
  const [command, input, ...rest] = process.argv.slice(2);
  if (!command || !input) fail(usage());
  const options = parse_Options(rest);

  const record = command === "fontsource"
    ? await get_From_Fontsource(input, options)
    : command === "convert"
      ? await convert_To_Woff2(input, options)
      : fail(`Unknown command "${command}".\n${usage()}`);

  await print_Record(record);
}

async function get_From_Fontsource(id: string, options: Options): Promise<Font_Record> {
  if (!/^[a-z0-9-]+$/.test(id)) fail(`Fontsource id "${id}" must be lowercase letters, digits and hyphens (for example "instrument-sans").`);
  const out_Dir = required_Value(options, "out");
  const file_Name = required_Value(options, "name");
  const is_Static = options.flags.has("static");
  const subset = options.values.get("subset") ?? "latin";
  const style = options.values.get("style") ?? "normal";

  // The variable package ships one file per axis set: "wght" is weight only,
  // "standard" carries every axis the family has.
  const package_Name = is_Static ? `@fontsource/${id}` : `@fontsource-variable/${id}`;
  const variant = is_Static
    ? required_Value(options, "weight")
    : options.values.get("axis") ?? "wght";
  const version = await resolve_Version(package_Name, required_Value(options, "version"));
  const remote_File = `${id}-${subset}-${variant}-${style}.woff2`;
  const base_Url = `https://cdn.jsdelivr.net/npm/${package_Name}@${version}`;

  const font_Bytes = await download(`${base_Url}/files/${remote_File}`, package_Name, version, id);
  assert_Woff2(font_Bytes, remote_File);
  const metadata = JSON.parse((await download(`${base_Url}/metadata.json`, package_Name, version, id)).toString("utf8"));
  const licence_Text = await download(`${base_Url}/LICENSE`, package_Name, version, id);

  const licence_Type: string = metadata.license?.type ?? "unknown";
  const licence_File = licence_Type.startsWith("OFL") ? "OFL.txt" : "LICENSE.txt";
  const target = join(resolve(out_Dir), `${file_Name}.woff2`);

  await mkdir(resolve(out_Dir), { recursive: true });
  await write_Guarded(target, font_Bytes, options.flags.has("force"));
  await write_Licence(join(resolve(out_Dir), licence_File), licence_Text);

  console.log(`Copyright: ${metadata.license?.attribution ?? "not stated in metadata.json"}`);
  const upstream: string = metadata.source ?? "not stated";
  const google_Note = upstream.includes("google/fonts")
    ? " (the open-source repository the files were published in, not the Google Fonts service)"
    : "";
  console.log(`Upstream: ${upstream}${google_Note}`);
  return {
    file_Path: relative(Project_Root, target),
    source: `${package_Name}@${version}, files/${remote_File}`,
    licence: licence_Type,
    licence_File: relative(Project_Root, join(resolve(out_Dir), licence_File)),
  };
}

async function convert_To_Woff2(input_Path: string, options: Options): Promise<Font_Record> {
  const out_Dir = required_Value(options, "out");
  const file_Name = required_Value(options, "name");
  const extension = extname(input_Path).toLowerCase();
  if (extension === ".woff2") fail(`${input_Path} is already WOFF2; copy it instead of converting.`);
  if (extension !== ".ttf" && extension !== ".otf") {
    fail(`Cannot convert "${extension}" files. Start from a .ttf or .otf (woff2_compress reads only those).`);
  }

  // woff2_compress writes next to its input, so work on a copy in a temp folder.
  const work_Dir = await mkdtemp(join(tmpdir(), "fetch_Font-"));
  try {
    const work_Input = join(work_Dir, basename(input_Path));
    await copyFile(resolve(input_Path), work_Input);
    const result = spawnSync("woff2_compress", [work_Input], { encoding: "utf8" });
    if (result.error && (result.error as NodeJS.ErrnoException).code === "ENOENT") {
      fail("woff2_compress is not installed. Install the Google woff2 tools: Arch/Manjaro `sudo pacman -S woff2`, Debian/Ubuntu `sudo apt install woff2`, macOS `brew install woff2`.");
    }
    if (result.status !== 0) fail(`woff2_compress failed (exit ${result.status}):\n${result.stderr || result.stdout}`);

    const font_Bytes = await readFile(join(work_Dir, `${basename(input_Path, extension)}.woff2`));
    assert_Woff2(font_Bytes, `${file_Name}.woff2`);
    const target = join(resolve(out_Dir), `${file_Name}.woff2`);
    await mkdir(resolve(out_Dir), { recursive: true });
    await write_Guarded(target, font_Bytes, options.flags.has("force"));

    console.log("Converting is a modification of the font. Read its licence before shipping the result (the fontkit command in the skill's Fonts/sources_And_Licences.md), and copy the vendor's licence text next to the file.");
    return {
      file_Path: relative(Project_Root, target),
      source: `${basename(input_Path)} converted with woff2_compress; record where the original came from`,
      licence: "check the font's licence",
      licence_File: null,
    };
  } finally {
    await rm(work_Dir, { recursive: true, force: true });
  }
}

async function print_Record(record: Font_Record) {
  const bytes = await readFile(resolve(record.file_Path));
  const sha256 = createHash("sha256").update(bytes).digest("hex");
  console.log(`\nWrote ${record.file_Path} (${bytes.length} bytes)`);
  if (record.licence_File) console.log(`Licence text: ${record.licence_File}`);
  console.log(`SHA-256: ${sha256}`);
  await print_Font_Facts(bytes);
  console.log(`\nFont record row:\n| <role> | ${record.file_Path} | ${record.source} | ${record.licence} | ${record.licence_File ?? "<add the licence text>"} |`);
  console.log("\nNext: register the file in font_Config.js with fontProviders.local(), then record this row and the hash.");
}

// Axes tell weight-only ("wght") from all-axes files; fontkit is optional here.
async function print_Font_Facts(bytes: Buffer) {
  // The specifier is a variable so projects without fontkit types still typecheck.
  const fontkit_Specifier = "fontkit";
  let fontkit: { create(bytes: Buffer): Font_Facts };
  try {
    fontkit = await import(fontkit_Specifier);
  } catch {
    console.log("Axes not checked: fontkit is not installed here (bun add -d fontkit).");
    return;
  }
  const font = fontkit.create(bytes);
  const axes = Object.keys(font.variationAxes ?? {});
  console.log(`Family: ${font.familyName}, version: ${font.version}`);
  console.log(`Embedded licence URL: ${font.getName("licenseURL") ?? "none"}`);
  console.log(`Variable axes: ${axes.length ? axes.join(", ") : "none (static font)"}`);
}

async function resolve_Version(package_Name: string, requested: string) {
  if (requested !== "latest") {
    if (!/^\d+\.\d+\.\d+$/.test(requested)) fail(`--version must be an exact x.y.z or "latest", got "${requested}".`);
    return requested;
  }
  const response = await fetch(`https://data.jsdelivr.com/v1/packages/npm/${package_Name}/resolved?specifier=latest`);
  if (!response.ok) fail(`Could not resolve the latest version of ${package_Name} (HTTP ${response.status}). Check the id on https://fontsource.org/fonts.`);
  const version: string = (await response.json()).version;
  console.log(`Resolved ${package_Name}@latest to ${version}; record this version.`);
  return version;
}

async function download(url: string, package_Name: string, version: string, id: string) {
  const response = await fetch(url);
  if (!response.ok) {
    fail(`HTTP ${response.status} for ${url}\nCheck the id, subset, style and axis/weight. Files of this package: https://data.jsdelivr.com/v1/packages/npm/${package_Name}@${version}?structure=flat (family page: https://fontsource.org/fonts/${id}).`);
  }
  return Buffer.from(await response.arrayBuffer());
}

function assert_Woff2(bytes: Buffer, label: string) {
  if (bytes.length === 0 || bytes.subarray(0, 4).toString("latin1") !== Woff2_Magic) {
    fail(`${label} is not a WOFF2 file (missing "wOF2" signature, ${bytes.length} bytes).`);
  }
}

async function write_Guarded(target: string, bytes: Buffer, force: boolean) {
  const existing = await readFile(target).catch(() => null);
  if (existing && !existing.equals(bytes) && !force) {
    fail(`${relative(Project_Root, target)} already exists with different content. Pass --force to replace it.`);
  }
  await writeFile(target, bytes);
}

async function write_Licence(target: string, text: Buffer) {
  const existing = await readFile(target).catch(() => null);
  if (existing && !existing.equals(text)) {
    fail(`${relative(Project_Root, target)} already exists with different text. Compare it with the new licence by hand; two files of one family share one licence text.`);
  }
  await writeFile(target, text);
}

function parse_Options(args: string[]): Options {
  const options: Options = { values: new Map(), flags: new Set() };
  for (let index = 0; index < args.length; index++) {
    const argument = args[index];
    if (!argument.startsWith("--")) fail(`Unexpected argument "${argument}".\n${usage()}`);
    const key = argument.slice(2);
    if (Flag_Options.has(key)) {
      options.flags.add(key);
    } else if (Value_Options.has(key)) {
      const value = args[++index];
      if (value === undefined || value.startsWith("--")) fail(`--${key} needs a value.`);
      options.values.set(key, value);
    } else {
      fail(`Unknown option --${key}.\n${usage()}`);
    }
  }
  return options;
}

function required_Value(options: Options, key: string) {
  const value = options.values.get(key);
  if (!value) fail(`--${key} is required.\n${usage()}`);
  return value;
}

function usage() {
  return [
    "Usage (run from the project root):",
    "  bun fetch_Font.ts fontsource <id> --version <x.y.z|latest> --out <dir> --name <File_Name> [--axis wght] [--subset latin] [--style normal] [--static --weight 400] [--force]",
    "  bun fetch_Font.ts convert <font.ttf|font.otf> --out <dir> --name <File_Name> [--force]",
  ].join("\n");
}

function fail(message: string): never {
  throw new Error(message);
}

main().catch((error) => {
  console.error(error instanceof Error ? error.message : error);
  process.exitCode = 1;
});
