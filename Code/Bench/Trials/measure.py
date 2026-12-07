import hashlib
import os
import random
import shutil
from collections import defaultdict
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from design import CURRENT, DECODE_IDS, DEFAULT, GENERATED, HTTP_IDS, LEVELS, PREVIOUS, ROOT, SUFFIXES, TIMED, append_row, read_rows, write_rows
from inputs import stage_fixtures, stage_release
from Trials.compression import Profile, cache_metrics, compress, keep_sidecar, stage_tree, verify_outputs
from Trials.meter import Blocks

BYTE_ALLOWANCE = 0.05
COHORTS = {
    "html-small": ("html-notice", "html-hours", "html-library", "html-faq", "html-schedule"),
    "html-large": ("html-404-en", "html-listing-de", "html-home-en", "html-article-fr", "html-article-zh"),
    "css-small": ("css-header", "css-chart", "css-reset", "css-card", "css-palette", "css-layout"),
    "css-large": ("css-mdx", "css-expressive", "css-404", "css-posts", "css-main"),
    "js-small": ("js-404", "js-toc-mobile", "js-theme", "js-tables", "js-chart"),
    "js-large": ("cytoscape", "echarts"),
    "svg-small": ("svg-dot", "lucide-check", "svg-favicon", "svg-map-small", "svg-umami"),
    "svg-large": ("svg-name-resolution", "svg-map-medium", "svg-map-large"),
}


def repeated(cells, repeats, rng_seed):
    # One appearance per treatment in each repeat block keeps slow phases from clustering.
    for repetition in range(repeats):
        order = list(cells)
        random.Random(rng_seed + repetition).shuffle(order)
        yield from ((repetition, cell) for cell in order)


class Study:
    def __init__(self, binary, release_root, data, fixtures):
        self.binary = binary
        self.release_root = release_root
        self.data = data
        self.fixtures = fixtures
        self.by_id = {row["id"]: row for row in fixtures}
        self.work = GENERATED / "Work"
        self.work.mkdir(parents=True, exist_ok=True)
        self.logs = GENERATED / "Logs"
        self.logs.mkdir(parents=True, exist_ok=True)
        self.kept = GENERATED / "Encodings"
        self.blocks = Blocks()
        self.journal = data / "runs.csv"
        self.runs = read_rows(self.journal) if self.journal.exists() else []

    def remember(self, row):
        append_row(self.journal, row)
        self.runs.append(row)

    def accepted(self, phase, cell):
        return [row for row in self.runs if row["phase"] == phase and row["cell"] == cell and str(row["accepted"]) == "1"]

    def trial(self, phase, cell, profile, prepare, capture=False, keep=False):
        self.blocks.before()
        count = sum(row["phase"] == phase and row["cell"] == cell for row in self.runs) + 1
        if count > 20:
            raise RuntimeError(f"Twenty attempts are recorded for {phase}/{cell}; examine the journal before retrying")
        safe_name = cell.replace("/", "_")
        log = self.logs / f"{phase}-{safe_name}-{count}.log"
        with TemporaryDirectory(prefix=f"{phase}-", dir=self.work) as temp:
            root = Path(temp)
            stage = root / "site"
            cache = prepare(stage)
            measured = compress(self.binary, stage, profile, log, cache)
            input_count = input_bytes = 0
            sizes = {codec: "" for codec in SUFFIXES}
            hits = cache_metrics(stage, profile, log, enabled=False)
            rows = {}
            error = None
            if not measured["exit_status"]:
                try:
                    sizes, rows, inputs = verify_outputs(stage, profile, capture)
                    input_count = len(inputs)
                    input_bytes = sum(path.stat().st_size for path in inputs)
                    hits = cache_metrics(stage, profile, log, enabled=cache is not None)
                    if keep and not measured["reject_reason"]:
                        for fixture_id in set(DECODE_IDS + HTTP_IDS):
                            row = self.by_id[fixture_id]
                            name = Path(row["path"]).name
                            for codec, level in profile.levels.items():
                                if (name, codec) in rows:
                                    keep_sidecar(stage, row, codec, level, self.kept)
                except (ValueError, OSError) as exc:
                    error = exc
                    measured["reject_reason"] = f"Verification failure: {exc}"
            accepted = int(not measured["reject_reason"])
            row = {"phase": phase, "cell": cell, "attempt": count, "block": self.blocks.number,
                   "levels_br_gz_zstd": profile.label(), "threads": profile.threads, "accepted": accepted,
                   "input_files": input_count, "input_bytes": input_bytes,
                   **{f"{codec}_bytes": value for codec, value in sizes.items()}, **hits, **measured}
            self.remember(row)
            if error is not None:
                raise error
            if measured["exit_status"] and "trial exceeded" not in measured["reject_reason"] and "worker reached" not in measured["reject_reason"]:
                raise RuntimeError(f"Compressor failed in {phase}/{cell}: {log.read_text()[-3000:]}")
            if not accepted:
                print(f"Rejected {phase}/{cell}/{count}: {measured['reject_reason']}", flush=True)
            return bool(accepted), rows

    def fixture_stage(self, fixture_rows):
        def prepare(stage):
            stage.mkdir()
            stage_fixtures(fixture_rows, stage)
        return prepare

    def byte_sweep(self):
        path = self.data / "bytes.csv"
        results = read_rows(path) if path.exists() else []
        completed = {(row["id"], row["codec"], int(row["level"])) for row in results}
        # Visit the decision levels first. The remaining levels receive the same verification.
        for codec in SUFFIXES:
            for level in (*TIMED[codec], *sorted(set(LEVELS[codec]) - set(TIMED[codec]))):
                rows = [row for row in self.fixtures if (row["id"], codec, level) not in completed]
                if not rows:
                    continue
                accepted = False
                while not accepted:
                    accepted, outputs = self.trial("bytes", f"{codec}-{level}", Profile({codec: level}),
                                                   self.fixture_stage(rows), capture=True, keep=True)
                for row in rows:
                    name = Path(row["path"]).name
                    results.append({"id": row["id"], "kind": row["kind"], "type": row["type"], "parent": row["parent"],
                                    "band_lower_bytes": row["band_lower_bytes"], "input_bytes": row["bytes"],
                                    "input_sha256": row["sha256"], "codec": codec, "level": level, **outputs[name, codec]})
                write_rows(path, results)
                print(f"Verified byte sweep: {codec} level {level} ({len(rows)} files).", flush=True)

    def repeat(self, phase, cell, profile, prepare, repetition, capture=False):
        while len(self.accepted(phase, cell)) <= repetition:
            accepted, rows = self.trial(phase, cell, profile, prepare, capture=capture)
            if accepted:
                return rows
        return {}

    def corpus_timing(self):
        cohort_rows = {name: [self.by_id[fixture_id] for fixture_id in ids] for name, ids in COHORTS.items()}
        write_rows(self.data / "cohorts.csv", [
            {"cohort": name, "id": row["id"], "bytes": row["bytes"]} for name, members in cohort_rows.items() for row in members
        ])
        cells = [(name, Profile({})) for name in cohort_rows]
        cells.extend((name, Profile({codec: level})) for name in cohort_rows for codec in SUFFIXES for level in TIMED[codec])
        total = len(cells)
        for index, (repetition, (name, profile)) in enumerate(repeated(cells, 5, 120), start=1):
            self.repeat("cohort", f"{name}@{profile.label()}", profile, self.fixture_stage(cohort_rows[name]), repetition)
            if index % total == 0:
                print(f"Finished cohort block {repetition + 1}/5.", flush=True)
        for repetition, profile in repeated([Profile({"brotli": 11}), Profile({"zstd": 22})], 5, 121):
            self.repeat("tail", f"echarts@{profile.label()}", profile, self.fixture_stage([self.by_id["echarts"]]), repetition)
        self.choose_candidate(cohort_rows)

    def choose_candidate(self, cohort_rows):
        path = self.data / "candidate.csv"
        if path.exists():
            return
        byte_totals = defaultdict(int)
        for row in read_rows(self.data / "bytes.csv"):
            if row["kind"] == "site":
                byte_totals[row["codec"], int(row["level"])] += int(row["output_bytes"])
        chosen = []
        for codec, default in DEFAULT.items():
            baseline = byte_totals[codec, default]
            acceptable = [level for level in LEVELS[codec] if byte_totals[codec, level] <= baseline * (1 + BYTE_ALLOWANCE)]
            measured = set(TIMED[codec])
            earlier = min(acceptable)
            smallest = min(LEVELS[codec], key=lambda level: byte_totals[codec, level])
            if smallest not in measured and byte_totals[codec, smallest] < 0.99 * min(byte_totals[codec, level] for level in measured):
                measured.add(smallest)
            measured.add(earlier)
            for level in sorted(measured - set(TIMED[codec])):
                profile = Profile({codec: level})
                for repetition, name in repeated(cohort_rows, 5, 123):
                    self.repeat("cohort", f"{name}@{profile.label()}", profile, self.fixture_stage(cohort_rows[name]), repetition)
            cpu_by_level = {}
            for level in sorted(set(acceptable) & measured):
                label = Profile({codec: level}).label()
                cpu_by_level[level] = sum(median(float(run["user_s"]) + float(run["system_s"])
                                               for run in self.accepted("cohort", f"{name}@{label}")) for name in cohort_rows)
            level = min(cpu_by_level, key=lambda value: (cpu_by_level[value], byte_totals[codec, value], value))
            chosen.append({"codec": codec, "level": level, "default_level": default, "site_panel_files": 34,
                           "site_panel_bytes": byte_totals[codec, level], "default_site_panel_bytes": baseline,
                           "sum_cohort_cpu_medians_s": cpu_by_level[level], "maximum_panel_growth": BYTE_ALLOWANCE,
                           "additional_timed_levels": " ".join(str(value) for value in sorted(measured - set(TIMED[codec])))})
        write_rows(path, chosen)
        print(f"Wrote candidate before full-release timing: {chosen}", flush=True)

    def full_release(self):
        source = stage_release(self.release_root, CURRENT)
        candidate = {row["codec"]: int(row["level"]) for row in read_rows(self.data / "candidate.csv")}
        cells = [(f"default-{threads}", Profile(DEFAULT, threads)) for threads in (1, 2, 4)]
        cells.append(("candidate-2", Profile(candidate, 2)))
        output = self.data / "release_files.csv"
        raw_files = read_rows(output) if output.exists() else []
        for repetition, (name, profile) in repeated(cells, 5, 124):
            capture = name in ("candidate-2", "default-2") and not any(row["cell"] == name for row in raw_files)
            rows = self.repeat("release", name, profile, lambda stage: stage_tree(source, stage), repetition, capture)
            if rows:
                runs = self.accepted("release", name)
                raw_files.extend(self.release_files(source, name, profile, runs[-1]["attempt"], rows))
                write_rows(output, raw_files)
            print(f"Release {name}: {len(self.accepted('release', name))}/5 accepted.", flush=True)

    def release_files(self, source, cell, profile, attempt, rows):
        for (relative, codec), row in rows.items():
            path = source / relative
            yield {"cell": cell, "attempt": attempt, "input_id": hashlib.sha256(relative.encode()).hexdigest(),
                   "extension": path.suffix[1:], "input_bytes": path.stat().st_size, "codec": codec,
                   "level": profile.levels[codec], **row}

    def cache_seed(self, release, source, profile):
        seed = GENERATED / "Cache_Seeds" / release
        if seed.exists():
            return seed
        seed.parent.mkdir(parents=True, exist_ok=True)
        while True:
            with TemporaryDirectory(prefix="prime-", dir=seed.parent) as temp:
                draft = Path(temp) / "cache"

                def prepare(stage):
                    stage_tree(source, stage)
                    return draft

                accepted, _ = self.trial("prime", release, profile, prepare)
                if accepted:
                    draft.rename(seed)
                    return seed

    def cache(self):
        previous = stage_release(self.release_root, PREVIOUS)
        current = stage_release(self.release_root, CURRENT)
        profile = Profile(DEFAULT, 2)
        seeds = {"warm": self.cache_seed(CURRENT, current, profile), "changed": self.cache_seed(PREVIOUS, previous, profile)}
        for repetition, name in repeated(("empty", "warm", "changed"), 3, 125):
            def prepare(stage):
                stage_tree(current, stage)
                cache = stage.parent / "cache"
                if name in seeds:
                    shutil.copytree(seeds[name], cache, copy_function=os.link)
                return cache

            self.repeat("cache", name, profile, prepare, repetition)
            print(f"Cache {name}: {len(self.accepted('cache', name))}/3 accepted.", flush=True)
