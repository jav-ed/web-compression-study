import hashlib
import json
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from design import CURRENT, EXTENSIONS, GENERATED, INPUTS, LADDER_SIZES, PREVIOUS, ROOT, SUFFIXES, band_of, read_rows, sha256, write_rows
from fixtures import VERSION, generated

SITE_COMMIT = "bac6eb7594e888ee3a2fd438ea23cd96b879e445"
MANIFEST = INPUTS / "manifest.csv"
RELEASE_MANIFEST = INPUTS / "releases.csv"
EXPRESSIVE_URL = "https://javedab.com/_astro/ec.1tpk7.css"
EXPRESSIVE_SHA = "b9c7a449dd89abca2b2eda8e43132cc40d14da8e754e73449a3b2ec3f2bbd581"
SITE_FILES = {
    "html-404-en.html": "en/404/index.html",
    "html-404-zh.html": "zh/404/index.html",
    "html-home-en.html": "en/index.html",
    "html-home-de.html": "de/index.html",
    "html-home-fr.html": "fr/index.html",
    "html-listing-de.html": "de/publikationen/programmierung/web/index.html",
    "html-listing-en.html": "en/pub/coding/web/index.html",
    "html-article-fr.html": "fr/publications/programmation/web/diagrammes-sans-bibliotheque/index.html",
    "html-article-es.html": "es/publicaciones/programacion/web/echarts-en-astro/index.html",
    "html-article-zh.html": "zh/pub/coding/web/astro-caddy-config/index.html",
    "css-header.css": "_astro/Top_Header_Main.CWOJDaEd.css",
    "css-chart.css": "_astro/T_Chart.Bm2Jpuxw.css",
    "css-mdx.css": "_astro/mdx_Components.uYOQNXNR.css",
    "css-expressive.css": "_astro/ec.1tpk7.css",
    "css-404.css": "_astro/404.LZd_s9ZX.css",
    "css-posts.css": "_astro/posts_Main.I4862f_X.css",
    "css-main.css": "_astro/_..BN6EdNpB.css",
    "js-404.js": "_astro/Error_404_Document.astro_astro_type_script_index_0_lang.BdmplaHH.js",
    "js-theme.js": "_astro/theme_Changer.BYM3e1Sg.js",
    "js-toc.js": "_astro/Toc_Pc.astro_astro_type_script_index_0_lang.MKRNeGMJ.js",
    "js-toc-mobile.js": "_astro/Small_Side_Toc.astro_astro_type_script_index_0_lang.C67tgvFm.js",
    "js-post.js": "_astro/Post_Layout.astro_astro_type_script_index_0_lang.D-_cA-2Y.js",
    "js-tables.js": "_astro/Table_Tools.astro_astro_type_script_index_0_lang.Bh0bSAMc.js",
    "js-header.js": "_astro/Top_Header_Main.astro_astro_type_script_index_0_lang.CS60Ohpl.js",
    "js-chart.js": "_astro/E_Chart.astro_astro_type_script_index_0_lang.w5ozTO4J.js",
    "svg-favicon.svg": "favicon.svg",
    "svg-route-conflict.svg": "_astro/route_conflict.iWvCghK9.svg",
    "svg-umami.svg": "_astro/umami_architecture.YjlPtb7x.svg",
    "svg-chart-render.svg": "_astro/chart_two_renders.b2pHJEh4.svg",
    "svg-renderer.svg": "_astro/renderer_vs_skill.DdK0RxM5.svg",
    "svg-name-resolution.svg": "_astro/name_resolution.B0-jj_fK.svg",
    "sitemap-index.xml": "sitemap-index.xml",
    "sitemap-full.xml": "sitemap-0.xml",
    "robots.txt": "robots.txt",
}
DOWNLOADS = {
    "echarts.js": ("echarts@6.0.0/dist/echarts.min.js", "6.0.0", "Apache-2.0 with notices",
                   1117939, "baa8dfe7e1d9336b98e8986ba7e20ea15e7cdbea1ef42a59d59478632fa45a1d"),
    "cytoscape.js": ("cytoscape@3.33.2/dist/cytoscape.min.js", "3.33.2", "MIT",
                     434107, "f75bb1eb6f4175334a6af069a75f6a031510091b9bbcb08a73fc9ec475743c6d"),
    "lucide-check.svg": ("lucide-static@0.556.0/icons/check.svg", "0.556.0", "ISC and MIT",
                         316, "721bfe900673c242663d1b1c2bd855e4bfc1dd988528dcfa3f9425b3651b6f2b"),
    "sql-wasm.wasm": ("sql.js@1.13.0/dist/sql-wasm.wasm", "1.13.0", "MIT and public domain, see notices",
                      659806, "0734155c83e493983d1f2ff5b09a4fab6e35a32e9449c7e4e545756439f62d73"),
}


def store_file(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError(f"Refusing to overwrite changed fixture {path}")
        return
    path.write_bytes(content)


def fetch(path, url, expected_hash):
    if not path.exists():
        with urlopen(url, timeout=30) as response:
            content = response.read(4 * 1024 * 1024 + 1)
        if hashlib.sha256(content).hexdigest() != expected_hash:
            raise ValueError(f"SHA-256 mismatch fetching {url}")
        store_file(path, content)
    elif sha256(path) != expected_hash:
        raise ValueError(f"SHA-256 mismatch for {path}. Remove the changed download before retrying.")


def row_for(path, kind, source, version, licence, minified, language, size, digest, parent=""):
    return {
        "id": path.stem, "type": path.suffix[1:], "path": path.relative_to(ROOT).as_posix(),
        "kind": kind, "source": source, "version": version, "licence": licence, "minified": minified,
        "language": language, "bytes": size, "sha256": digest, "band_lower_bytes": band_of(size), "parent": parent,
    }


def site_rows(release_root, freeze):
    for name, source in SITE_FILES.items():
        suffix = Path(name).suffix[1:]
        path = INPUTS / "Site" / suffix.capitalize() / name
        origin = f"{CURRENT}/{source}"
        licence = "Owner-authorized, see notices"
        if name == "css-expressive.css":
            path = GENERATED / "External" / name
            origin = EXPRESSIVE_URL
            licence = "MIT, Expressive Code 0.44.4"
            fetch(path, origin, EXPRESSIVE_SHA)
        elif freeze:
            store_file(path, (release_root / CURRENT / source).read_bytes())
        language = name.rsplit("-", 1)[-1][:2] if suffix == "html" else "none"
        if suffix == "svg" and name != "svg-favicon.svg":
            language = "en"
        compact = "yes" if suffix in ("html", "css", "js", "xml") else "no"
        yield row_for(path, "site", origin, SITE_COMMIT, licence, compact, language, path.stat().st_size, sha256(path))


def generated_rows():
    for name, content in generated().items():
        path = GENERATED / "Fixtures" / name
        store_file(path, content)
        language = "de" if path.stem == "html-hours" else "en" if path.suffix in (".html", ".txt", ".svg", ".json", ".xml") else "none"
        yield row_for(path, "generated", "Code/Bench/fixtures.py", VERSION, "ISL-C 1.2",
                      "yes" if path.suffix == ".json" else "no", language, len(content), sha256(path))


def external_rows():
    for name, (source, version, licence, size, digest) in DOWNLOADS.items():
        url = f"https://cdn.jsdelivr.net/npm/{source}"
        path = GENERATED / "External" / name
        fetch(path, url, digest)
        if path.stat().st_size != size:
            raise ValueError(f"Wrong pinned length for {url}")
        yield row_for(path, "external", url, version, licence,
                      "yes" if path.suffix == ".js" else "no", "none", size, digest)


def ladder_rows(corpus):
    by_id = {row["id"]: row for row in corpus}
    for parent in ("echarts", "json-export", "html-home-en"):
        source = by_id[parent]
        content = (ROOT / source["path"]).read_bytes()
        for size in LADDER_SIZES:
            if size > len(content):
                continue
            path = GENERATED / "Ladder" / f"{parent}-{size}.{source['type']}"
            store_file(path, content[:size])
            yield row_for(path, "prefix", f"First {size} bytes of {source['path']}", source["version"],
                          source["licence"], source["minified"], source["language"], size, sha256(path), parent)


def prepare(release_root, freeze=False):
    rows = [*site_rows(release_root, freeze), *generated_rows(), *external_rows()]
    rows.extend(ladder_rows(rows))
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Fixture IDs must be unique")
    if freeze:
        if MANIFEST.exists() or RELEASE_MANIFEST.exists():
            raise FileExistsError("Use a new fixture version when changing a frozen manifest")
        release_rows = [release_identity(release_root / release, release) for release in (PREVIOUS, CURRENT)]
        write_rows(MANIFEST, rows)
        write_rows(RELEASE_MANIFEST, release_rows)
    if read_rows(MANIFEST) != [{key: str(value) for key, value in row.items()} for row in rows]:
        raise ValueError(f"Prepared inputs differ from the frozen manifest {MANIFEST}")
    return read_rows(MANIFEST)


def originals(root):
    if not root.is_dir():
        raise FileNotFoundError(f"The pinned release directory is missing: {root}")
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink in the frozen release: {path}")
        if path.is_file() and path.suffix[1:] not in SUFFIXES.values():
            yield path


def eligible(path):
    return not path.name.startswith(".") and path.suffix[1:].lower() in EXTENSIONS


def release_identity(root, release):
    digest = hashlib.sha256()
    count = size = eligible_count = eligible_size = 0
    for path in originals(root):
        length = path.stat().st_size
        digest.update((json.dumps([path.relative_to(root).as_posix(), length, sha256(path)]) + "\n").encode())
        count += 1
        size += length
        if eligible(path):
            eligible_count += 1
            eligible_size += length
    return {"release": release, "files": count, "bytes": size, "eligible_files": eligible_count,
            "eligible_bytes": eligible_size, "sha256": digest.hexdigest()}


def stage_release(release_root, release):
    expected = next(row for row in read_rows(RELEASE_MANIFEST) if row["release"] == release)
    root = GENERATED / "Releases" / release
    if not root.exists():
        root.parent.mkdir(parents=True, exist_ok=True)
        source = release_root / release
        with TemporaryDirectory(dir=root.parent) as temp:
            draft = Path(temp) / "release"
            for path in originals(source):
                copy = draft / path.relative_to(source)
                copy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, copy)
            verify_release(draft, release, expected)
            draft.rename(root)
    verify_release(root, release, expected)
    return root


def verify_release(root, release, expected):
    actual = {key: str(value) for key, value in release_identity(root, release).items()}
    if actual != expected:
        raise ValueError(f"Frozen release mismatch for {root}: {actual}, expected {expected}")


def stage_fixtures(rows, destination):
    for row in rows:
        source = ROOT / row["path"]
        os.link(source, destination / source.name)
