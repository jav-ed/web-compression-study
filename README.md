<picture>
  <source media="(prefers-color-scheme: dark)" srcset="Project_Manag/Docs/Brand/readme-opening-dark.svg">
  <img src="Project_Manag/Docs/Brand/readme-opening-light.svg" width="100%" alt="Which level is worth the wait? File size against CPU time for every measured level. The marked levels are gzip 7, Zstandard 15 and Brotli 10.">
</picture>

# Web Compression Study

Before a static site goes online, its text files can be compressed once, for every visitor. Which format, and which level? We measured 46 levels of Brotli, gzip and Zstandard on 83 inputs.

**[Findings](findings.md)** · **[Questions](questions.md)** · **[Machine and method](machine.md)** · **[Charts](Charts)**

## In short

A slightly lower level saves most of the waiting. For one release of javedab.com, this cut the compression time from **22.3 to 7.7 seconds**, and the files grew only a little:

| Format | Usual setting of compressor | Good choice | Files grow by |
|---|---|---|---|
| Brotli | 11 | **10** | 1.48% |
| gzip | 12 | **7** | 3.53% |
| Zstandard | 19 | **15** | 1.43% |

- **Brotli gave the smallest files** of the three on this site.
- **Very small files can be skipped.** On this site, files under 512 bytes were 44 of 341, and leaving them out added about 4 KB in total.

The times come from one server, with two workers and without a cache. The [findings](findings.md) say how far each answer reaches.

## Use the result

The files were compressed with [compressor](https://github.com/jav-ed/compressor), a small tool that writes the `.br`, `.gz` and `.zst` files next to your build:

```bash
compressor --dir dist --brotli-level 10 --gzip-level 7 --zstd-level 15 --threads 2
```

[Inputs and licenses](Inputs/licences.md) lists the test files and where they come from. The related study on pictures is [web-perf-studies](https://github.com/jav-ed/web-perf-studies): AVIF, WebP, JPEG XL and others.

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

## License

Open source under the [Islamic Software License, Copyleft (ISL-C) 1.2](LICENSE). You may use, change and share it, and changed versions stay open too. It does not allow harmful uses, so it is not on the OSI's list.

Responsibility · [Inshallah](https://zetunweb.com/en/inshallah/)

Created by [Zetun Web](https://zetunweb.com/en/)
