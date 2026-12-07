# Study layout

*Where the scripts, inputs, data and report of the study sit. Read it before adding a file to the study. The layout may still change while the matrix is settled; this page changes with it.*

The repository holds one study, so its folders sit at the root, beside the shared `Project_Manag/` and `Code/Just/`.

```
02_Web_Compression_Study/
├── questions.md        # what the study answers, from the side of a site builder
├── findings.md         # the report: answers in the order of questions.md, each with its numbers and the script behind them
├── machine.md          # hardware, OS, Compressor commit and the library versions, server load during the runs
├── Code/
│   ├── Bench/          # the scripts that produce every figure; one entry point runs the whole study
│   └── Just/           # the Scratch cleanup recipe (doc-start scaffold)
├── Inputs/             # the files that are compressed, each with its source and licence in Inputs/licences.md
├── Data/               # raw results as CSV, committed: they are the evidence
├── Charts/             # chart images and chart-ready data (CSV or JSON)
└── Generated/          # compressed outputs, a copied build, the Compressor cache; gitignored
```

- **Committed:** the questions, the report, the scripts, the inputs a script cannot rebuild, the raw CSV and the chart data. A reader can check every figure and rerun it.
- **Not committed:** anything a script rebuilds (`Generated/`), which keeps a public repository light. Input files that a script can fetch or build again (a pinned release of a library, a site build) are fetched by the script with a fixed version and checksum, not committed.
- **Licences:** the repository is public, so every input file names its source and licence. Allowed: the owner's own files (javedab.com pages and styles), files generated in code, and openly licensed files (MIT, Apache 2.0, CC0, CC BY with attribution).
- **The Compressor cache:** the Compressor keeps hardlinks in `<parent of the folder>/Cache/Super_Compressor`. The scripts put every folder they compress inside `Generated/`, so the cache lands there too, and they turn it off (`--no-cache`) where it would skew a timing.
- **Where it runs.** `machine.md` names the host, the memory limit and the Compressor build of each round. Paths are in [Internal repo paths](../Setup/internal_Repo_Paths.md).
