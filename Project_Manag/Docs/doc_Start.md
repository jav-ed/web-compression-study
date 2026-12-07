# doc_Start

*This `doc_Start.md` is the docs entry point, structured so an agent can quickly decide what to read and what to skip. It opens with a short summary of the repo and key entry-point files, then routes to each topic area through labeled links. Open a linker only when the task calls for it; the labels are written to make that decision possible without clicking.*

Web_Compression_Study is one reproducible study, public on GitHub as `jav-ed/web-compression-study`: which files of a static site to precompress, with which format (Brotli, gzip, Zstandard) and at which level. It measures a matrix of format, level, file type and file size, and records the bytes saved, the compression time, the CPU and the memory. The files are compressed with the owner's Compressor (a Rust tool, see [Descr](Descr/linker_Descr.md)). The benchmarks run on g12, the live server that also serves javedab.com; the repository is edited and committed on javPc. The findings will inshallah become posts on javedab.com (the Jav_Web repository).

Entry points:

- `README.md`: the public front page.
- `questions.md` gives the decisions the study measures, from the side of a site builder. `findings.md` opens with the deploy choice and then answers the questions in order.

## Docs

- [Architecture](Architecture/linker_Architecture.md): how the repository is laid out (questions, scripts, input files with their licences, raw CSV, chart data, findings report), what is committed and what a script rebuilds into the gitignored `Generated/`.
- [Decisions](Decisions/linker_Decisions.md): the measurement rules every benchmark follows (lowest priority on the live server g12, repeats and medians, the machine described, the Compressor build named by commit) and why this study is its own public GitHub repository under the ISL-C licence.
- [Descr](Descr/linker_Descr.md): what the study asks and the tool it measures with: the Compressor, its flags and levels, which build the benchmarks use and where its source is.
- [Brand](Brand/linker_Brand.md): the voice of the reports and the README: answer first, every claim with its evidence, where a result stops, no hype. Read it before writing any text a person reads.
- [Research](Research/linker_Research.md): quick lookups that support the study, one file per question; empty so far.
- [Setup](Setup/linker_Setup.md): the checkout paths on javPc and g12 (with the Codex worker target), the Compressor source and binary paths, external reference clones and the Scratch cleanup.
- [Open issues](../Live_Working/open_Issues.md): what is running and what is still to decide.

## Repo References

- [Internal repo paths](Setup/internal_Repo_Paths.md): first-party repo shortcut names and host-scoped checkout paths. Use this for repos the project owns or operates across machines.
- [External reference repos](Setup/repos_List.md): third-party or external shallow clones that belong under the gitignored `/Repos/` folder. Use this for upstream source/docs clones used as references.
