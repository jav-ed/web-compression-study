# Machine and measurement method

The measurements ran on g12 on 2026-12-07. The public fixture panel pins its inputs by SHA-256. The whole-site and cache comparisons use the p120 and p118 deployment artifacts identified by the release-tree hashes. [Fixture identities](Inputs/manifest.csv), [release identities](Inputs/releases.csv)

## Host and tools

| Item | Value |
| --- | --- |
| Host | g12, the owner's cloud server, which also serves mail and the websites |
| CPU | AMD EPYC 9645, four visible vCPUs, one hardware thread per visible core |
| Host memory | 7.8 GiB RAM and 2.0 GiB host swap |
| Worker memory | 3,221,225,472 bytes, cgroup v2 with swap allowance zero |
| OS | Debian GNU/Linux 13 (trixie), x86-64, Linux 6.12 kernel; patch levels left out on purpose |
| Compiler information in binary | rustc 1.99.1, GCC 16.2.1, LLD 23.1.1 |
| Independent verification commands | Brotli CLI 1.1.0, GNU gzip 1.13, Zstandard CLI 1.5.7 |
| Reader server | Caddy 2.11.7, using a loopback listener on temporary fixtures |
| Python environment | CPython 3.13.5, packages pinned in `uv.lock` |

The Compressor is the `main` build prepared on javPc at `f6f6757ae8381d045504d1103f42e9973e7265ef`, binary SHA-256 `ee7a27421cfc61ed6251c3b3c625ed14d9be37c75598a8047712ff15e29ecb8e`. It reports version `0.1.0`. Codec libraries are linked into this artifact. Its lockfile lists `brotli2` 0.3.2 and `brotli-sys` 0.3.2 (vendored Brotli C 0.6.0), `libdeflate-sys` 1.25.0 (libdeflate C 1.25), and `zstd-sys` `2.0.16+zstd.1.5.7` (Zstd C 1.5.7). The worker pool uses Rayon 1.11.0. Brotli uses `lgwin=22`, with text mode for text and generic mode for Wasm. [Compressor description](Project_Manag/Docs/Descr/compressor.md)

The separate decoder comparison uses Python Brotli 1.2.1, zlib 1.3.1 for gzip, and python-zstandard 0.26.0 with Zstd 1.6.0. These timings include the Python API and output-buffer allocation. The independent verification commands above check correctness for both the byte sweep and all accepted process timings. [Decoder code](Code/Bench/decoder.py), [dependency lock](uv.lock)

The Compressor invocations began at 02:27 UTC and the last decoder batch was at 02:49 UTC. The sum of measured Compressor wall times was 786.61 seconds, including cache primes and the rejected prime. Across the Compressor and decoder journals, 1-minute load ranged from 0.04 to 3.00 before trials and 0.04 to 3.26 afterwards. The maximum sampled worker memory during a Compressor run was 680,742,912 bytes. The cgroup reported zero memory limit and OOM events. One cache prime was rejected because the harness expected a single space in the gzip summary. The accepted rerun used a parser that recognizes the summary padding. [Compressor trial journal](Data/runs.csv), [decoder trial journal](Data/decode.csv)

## Timing and checks

- Every Compressor invocation runs at `nice -n 19 ionice -c 3`. The runner starts one Compressor at a time using `posix_spawn`. It measures monotonic elapsed time through process exit and records `wait4` user and system CPU time and peak resident set size (RSS). A low-overhead control runs the same batch with all codecs disabled. Its median RSS was 31,400 KiB for each batch, which gives the effective reporting floor for these small-file runs. [Timing code](Code/Bench/Trials/meter.py), [timing CSV](Data/runs.csv)
- The cgroup metric is sampled every 25 ms while each Compressor runs, with samples also taken around the process. It covers the whole worker, including charged page cache. Process RSS tracks the compressor process alone. Staging, verification and cache priming are outside measured wall time. The page cache stays under normal OS control. [Timing and trial code](Code/Bench/Trials/measure.py)
- The runner logs 1-, 5- and 15-minute load before and after each trial alongside CPU, I/O and memory pressure, and host CPU counters. It waits at 1-minute load of 3.25 or higher, pressure of 15% or higher, under 1 GiB available to the host, or at 75% of the worker limit. Trials lasting at least 250 ms are rejected for more than one estimated background CPU core, 0.2 cores of steal or I/O pressure above 20% of wall. The background estimate subtracts the child's measured CPU from host CPU consumption. Short trials retain the observations and use the quiet-start criteria. The study keeps rejection reasons in the raw CSV.
- Repeat blocks interleave the treatments in a fixed seeded order. The runner pauses for 12 seconds before a new active block once a trial boundary reaches 195 seconds. A single compressor invocation has an 85-second guard and an 85%-of-cap memory guard. Timing cells use five accepted trials, and cache cells use three. The report gives medians. [Measurement rules](Project_Manag/Docs/Decisions/measurement_Rules.md), [raw trial data](Data/runs.csv)
- After each successful run, the runner independently decodes each sidecar and compares the decoded bytes with the original. Zstd frame windows are checked against the HTTP 8 MiB limit. The `bytes.csv` and `release_files.csv` rows include input size, output size and sidecar SHA-256. [Byte CSV](Data/bytes.csv), [verification code](Code/Bench/Trials/compression.py), [RFC 9659](https://datatracker.ietf.org/doc/html/rfc9659)
