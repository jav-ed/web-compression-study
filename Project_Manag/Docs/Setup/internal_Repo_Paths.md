# Setup: Internal Repo Paths

This file records first-party repo shortcut names and host-scoped full checkout paths. Use shortcut names in docs first, then resolve them here only when an absolute path matters.

Full paths can differ between hosts and clones. Before relying on a full path, verify which host you are on. If this repo has a host-detection skill such as `remote-helper`, use that convention first.

External or third-party reference clones do not belong here. Track those in `repos_List.md`.

## Repo Shortcuts

| Shortcut | Host | Full path | Use |
|---|---|---|---|
| `Web_Compression_Study` (this repo) | javPc | `~/Schreibtisch/Javed/0_Right_Sirat/1_Code/04_Research/01_Public/02_Web_Compression_Study` | Where the repo is born, edited and committed. |
| `Web_Compression_Study` (this repo) | g12 | `~/Desk/Code/04_Research/01_Public/02_Web_Compression_Study` | The clone the benchmarks run in (Codex worker target `g12:Desk/Code/04_Research/01_Public/02_Web_Compression_Study`). |
| `Compressor` | javPc | `~/Schreibtisch/Javed/0_Right_Sirat/1_Code/01_Projects/07_Infrastruc/02_Web_Tools/02_Workfl_Comp/Compressor` | The tool's source (Forgejo `web-service-dev/rust_Compressor`); release builds are made here, because g12 has too little memory to compile it. |
| `Compressor` | g12 | `~/Desk/Code/Tools/rust_Compressor` | Source checkout on g12, to read; do not build here. |
| `Compressor` binary (study build) | g12 | `~/.local/share/web-compression-study/compressor` | The `main` build the study uses, compiled on javPc and copied over; `machine.md` names its commit. |
| `Compressor` binary (production) | g12 | `/usr/local/bin/compressor` | The binary the deploys use (version 0.1.0, no `--report`). Not replaced by the study. |
| `Web_Perf_Studies` | javPc | `~/Schreibtisch/Javed/0_Right_Sirat/1_Code/04_Research/01_Public/01_Web_Perf_Studies` | The sibling study (image formats) whose layout and rules this repo follows. |
| `Jav_Web` | javPc | `~/Schreibtisch/Javed/0_Right_Sirat/1_Code/02_Online_Presence/01_Jav_Web` | javedab.com: the site whose build files are compressed, and where the posts are written. |
| `Jav_Web` | g12 | `~/Desk/01_Static_Webs/01_Online_Presence/01_Jav_Web` | Second checkout of the site on g12; read-only for the study. |
