# Study layout

The study keeps its exact inputs and raw measurements next to a report a site builder can read first. The runner rebuilds working files under `Generated/` and produces the chart data and images from the CSV.

The repository holds one study, so its folders sit at the root, beside the shared `Project_Manag/` and `Code/Just/`.

```
02_Web_Compression_Study/
├── questions.md        # what the study answers, from the side of a site builder
├── findings.md         # the report: answers in the order of questions.md, each with its numbers and the script behind them
├── machine.md          # hardware, OS, Compressor commit and the library versions, server load during the runs
├── Code/
│   ├── Bench/
│   │   ├── run.py      # entry point for the study and individual phases
│   │   ├── inputs.py, fixtures.py, design.py
│   │   ├── Trials/     # Compressor runs, host metrics, verification and cutoff policy
│   │   ├── decoder.py, reader.py
│   │   └── charts.py
│   └── Just/           # the Scratch cleanup recipe (doc-start scaffold)
├── Inputs/             # owner-authorized fixtures, checksums and licences
├── Data/               # raw CSV, including accepted and rejected runs
├── Charts/             # chart-ready CSV and PNGs produced from Data/
└── Generated/          # compressed outputs, a copied build, the Compressor cache; gitignored
```

- **Fixture panel.** Commit the selected site originals under `Inputs/Site/`, with licences and SHA-256 in `Inputs/`. The runner generates the fixtures and prefixes and fetches the pinned downloads into `Generated/`. [Input licences](../../../Inputs/licences.md)
- **Release case study.** The runner checks a digest of every original in each release and copies verified originals into `Generated/Releases/`. The pinned p118 and p120 release trees come from the deployment artifacts. [Release identities](../../../Inputs/releases.csv)
- **Evidence.** Commit raw CSV under `Data/`, chart-ready CSV and PNG under `Charts/`, and the `uv.lock` used for the Python runner. `Generated/` holds working stages, logs, retained sidecars, and cache seeds.
- **Licences:** the repository is public, so every input file names its source and licence. Allowed: the owner's own files (javedab.com pages and styles), files generated in code, and openly licensed files (MIT, Apache 2.0, CC0, CC BY with attribution).
- **The Compressor cache.** The encoding and level comparisons use `--no-cache`. Cache trials use separate writable caches on the same filesystem as the staged release. Each trial starts from the intended cache index and artifacts.
- **Where it runs.** `machine.md` names the host, the memory limit and the Compressor build of each round. Paths are in [Internal repo paths](../Setup/internal_Repo_Paths.md).
