# Measurement rules

*How a benchmark in this repository is run and reported, so a reader can trust and repeat every figure. Taken from the sibling study `Web_Perf_Studies` (agreed with the owner on 2026-12-07) and adapted to compression.*

1. **Answer what a site builder decides.** The study measures what changes a decision (which files to compress, which format, which level, what it costs). A detail that changes no decision stays out of the report, however interesting.
2. **g12 is a live server.** It also runs mail and the websites. Every heavy command runs at the lowest priority (`nice -n 19`, `ionice -c 3`) inside the Codex worker's 3G memory cap. All four cores may be used, because the low priority makes mail and the websites go first; the thread count is a variable the study may test.
3. **Repeat and record.** Every timing runs several times, and the median is reported. Each run records the load average before and after; a run under clearly higher load is repeated, not averaged in.
4. **Name the build.** Every figure names the Compressor commit it was measured with, and the library versions behind it (the `brotli2`, `libdeflate-sys` and `zstd-sys` crates and the C libraries under them), in `machine.md`. The production binary on g12 and a newer build can differ.
5. **Check the output.** A compressed file counts only after it is decompressed again and matches the original byte for byte.
6. **Describe the machine.** Every figure comes with the CPU, the number of cores, RAM and OS in `machine.md`.
7. **Show the evidence.** Raw results are committed as CSV, and a script in the study reproduces each figure. A claim taken from elsewhere (browser support of an encoding, what a server sends) names its source and the date it was read.
