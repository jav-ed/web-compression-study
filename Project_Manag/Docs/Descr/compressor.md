# Compressor

*The tool the study measures with: what it does, the flags that matter here, and which build is used. Its full operator page is in the `web-comp-tools` skill; its developer docs are next to its source.*

The Compressor is the owner's Rust command line tool that precompresses a static build: for every text file it writes a `.br` (Brotli), a `.gz` (gzip, written by libdeflate, whose levels go up to 12) and a `.zst` (Zstandard) file beside it, so the web server (Caddy on g12) can send the compressed file without compressing on each request. javedab.com is compressed with it in every deploy.

- **Defaults:** Brotli level 11, gzip level 12, Zstandard level 19. File types: html, css, js, mjs, cjs, json, svg, xml, txt, wasm.
- **Flags the study varies:** `--brotli-level` (0 to 11), `--gzip-level` (1 to 12), `--zstd-level` (1 to 22), `--no-brotli`, `--no-gzip`, `--no-zstd`, `--threads`. `--no-cache` and `--force-recompress` keep earlier runs from shortening a timing. `--report` (a JSON inventory of what was written) and `--include-extension` exist only on the unmerged branch `codex/native-pack-compression` (commit d06d1a8), not in the build the study uses; the study inventories the outputs itself.
- **The cache:** hardlinks in `<parent of the folder>/Cache/Super_Compressor`, so an unchanged file is not compressed again. It needs the same filesystem as the folder.
- **Which build:** the study uses a build of the `main` branch, compiled on javPc (g12 has too little memory for a release build) and copied to g12; `machine.md` names its commit. Both it and the production binary on g12 report version 0.1.0, so the commit and the binary's SHA-256 identify a build, not the version. Paths of the source and both binaries: [Internal repo paths](../Setup/internal_Repo_Paths.md).
- `compressor --help` lists every flag.
