# Setup: External Reference Repos

Third-party or external repos cloned locally for source-code or documentation reference. The clones live in `/Repos/` at the repo root, which is fully gitignored. This file lives under `Project_Manag/Docs/Setup/` so it stays under git, and is the source of truth for what should be present in `/Repos/`. To repopulate on a fresh machine, run the clone commands below.

First-party repos do not belong here. Track those in [Internal repo paths](internal_Repo_Paths.md).

Convention: every clone uses `git clone --depth 1` and lands inside `/Repos/`. The full rules are in the `doc-start` skill (Repos convention).

## Repos

- (No repos cloned yet. Add entries in the format below as repos are added.)

<!--
- **<repo-name>**: one-line reason this is here (source code reference / documentation / both).
  - URL: https://github.com/<owner>/<repo>
  - Clone: `git clone --depth 1 https://github.com/<owner>/<repo> Repos/<repo-name>`
-->