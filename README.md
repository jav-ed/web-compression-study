# Web Compression Study

Measured answers to one question a website builder has before deploying a static site: which files to precompress, with which format and at which level. The study compares Brotli, gzip and Zstandard across their levels, on the kinds of text files a site ships (HTML, CSS, JavaScript, SVG, JSON, XML and others), small and large, and records the bytes saved, the time and the CPU and memory each setting costs.

The files are compressed with the [Compressor](Project_Manag/Docs/Descr/linker_Descr.md), a Rust tool that writes `.br`, `.gz` and `.zst` files next to a build's files, the way javedab.com is deployed.

Every figure names the machine it was measured on, and a script in this repository reproduces it. The findings feed posts on [javedab.com](https://javedab.com).

- [Findings](findings.md) gives the deploy recommendation, the measured trade-offs and the scope of each answer.
- [Questions](questions.md) defines the decisions the study measures.
- [Inputs and licences](Inputs/licences.md) documents the frozen fixture panel and the checksums of the two case-study releases.
- [Machine and method](machine.md) names the binary, dependencies and controls used on g12.

## Repeat the measurements

The runner uses Python on Linux, `uv`, the study Compressor binary named in `machine.md`, and the `brotli`, `gzip` and `zstd` decoder commands. The reader phase also uses Caddy. Install the project environment and choose a new output directory to keep the frozen CSV intact.

```bash
uv sync --locked --no-build
nice -n 19 ionice -c 3 uv run --locked python Code/Bench/run.py \
  --phase prepare bytes timing reader decode \
  --release-root /path/to/releases \
  --data-dir Generated/Reproduction/Data
```

Pass `--binary` to point to a copy of the exact study binary. The complete run uses the two release directories named in `Inputs/releases.csv`. If you have those artifacts, place them under one parent and pass `--release-root`.

```bash
nice -n 19 ionice -c 3 uv run --locked python Code/Bench/run.py \
  --release-root /path/to/releases \
  --data-dir Generated/Reproduction/Data --charts-dir Generated/Reproduction/Charts
```

The runner checks the source bytes and resumes accepted cells in the chosen data directory. The charts can also be regenerated directly from the published CSV.

```bash
nice -n 19 ionice -c 3 uv run --locked python Code/Bench/run.py --phase charts
```

## Licence

The [Islamic Software License - Copyleft (ISL-C)](LICENSE), version 1.2.
