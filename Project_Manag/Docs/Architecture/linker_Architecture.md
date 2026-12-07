# linker_Architecture

How the repository is laid out: the study sits at the root of the repository, with its questions, scripts, input files, raw results and report, so a reader who knows the sibling study `Web_Perf_Studies` finds the same shape here. The benchmarks run on g12; javPc is where the repository is edited and committed and where the Compressor is built. How a measurement is taken is a decision, not layout: see [Decisions](../Decisions/linker_Decisions.md).

## Docs

- [Study layout](study_Layout.md): the folders of the study (questions, report, machine notes, scripts in `Code/Bench/`, input files with their licences, raw CSV, chart data), what is committed and what a script rebuilds into the gitignored `Generated/`, and where a run on g12 puts its output. Read it before adding a file to the study.
