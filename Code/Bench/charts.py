from collections import defaultdict
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import EngFormatter, FuncFormatter, LogLocator, NullFormatter, PercentFormatter

from design import BAND_LABELS, BANDS, DEFAULT, SUFFIXES, read_rows, write_rows
from Trials.policy import cutoff_rows, saving_floor_rows

CODEC_NAMES = {"brotli": "Brotli", "gzip": "gzip", "zstd": "Zstandard"}
COLORS = {"brotli": "#006e62", "gzip": "#265cb0", "zstd": "#9c3d66"}
TYPES = ("html", "css", "js", "svg", "json", "xml", "txt", "wasm")


def figure(title, subtitle, rows=1, columns=3, width=11, height=4.5):
    fig, axes = plt.subplots(rows, columns, figsize=(width, height), squeeze=False)
    fig.patch.set_facecolor("#f9f8f4")
    fig.text(0.06, 0.965, title, fontsize=18, fontweight="bold", color="#1c2526", va="top")
    fig.text(0.06, 0.875, subtitle, fontsize=9.5, color="#435256", va="top")
    for axis in axes.flat:
        axis.set_facecolor("#fdfcf8")
        axis.spines[["top", "right"]].set_visible(False)
        axis.grid(axis="y", alpha=0.20)
        axis.tick_params(labelsize=8, length=3)
        axis.set_axisbelow(True)
    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.22, top=0.74, wspace=0.37, hspace=0.55)
    return fig, list(axes.flat)


def save(fig, target):
    fig.savefig(target, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


def level_curves(data, charts, source):
    panel = [row for row in source if row["kind"] != "prefix"]
    grouped = defaultdict(list)
    for row in panel:
        grouped[row["codec"], int(row["level"]), row["type"]].append((int(row["input_bytes"]), int(row["output_bytes"])))
    rows = []
    for (codec, level, extension), files in sorted(grouped.items()):
        rows.append({"codec": codec, "level": level, "type": extension, "files": len(files),
                     "median_output_bytes": median(size for _, size in files), "output_bytes": sum(size for _, size in files),
                     "input_bytes": sum(size for size, _ in files)})
    write_rows(charts / "level_bytes.csv", rows)
    fig, axes = figure("Compressed bytes by level", "Median output bytes within each file type across 64 fixtures. The vertical scale is logarithmic.")
    palette = ("#006e62", "#265cb0", "#9c3d66", "#af5200", "#684f98", "#3b6d84", "#596232", "#764e43")
    markers = ("o", "s", "^", "D", "P", "x", "v", "+")
    for axis, codec in zip(axes, SUFFIXES):
        for extension, color, marker in zip(TYPES, palette, markers):
            items = [row for row in rows if row["codec"] == codec and row["type"] == extension]
            axis.plot([row["level"] for row in items], [row["median_output_bytes"] for row in items],
                      color=color, marker=marker, markersize=3, linewidth=1.3, label=extension.upper())
        axis.set(title=CODEC_NAMES[codec], xlabel="Level", yscale="log", ylim=(10, 5e5))
    axes[0].set_ylabel("Median output bytes")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.035), ncols=8, frameon=False, fontsize=8)
    save(fig, charts / "level_bytes.png")
    candidates = {row["codec"]: int(row["level"]) for row in read_rows(data / "candidate.csv")}
    write_bands(charts, panel, candidates)
    write_rows(charts / "ladder.csv", [row for row in source if row["kind"] == "prefix"])


def write_bands(charts, panel, candidates):
    groups = defaultdict(list)
    for row in panel:
        codec, level = row["codec"], int(row["level"])
        for profile, levels in (("default", DEFAULT), ("candidate", candidates)):
            if level == levels[codec]:
                groups[profile, codec, row["type"], int(row["band_lower_bytes"])].append(int(row["input_bytes"]) - int(row["output_bytes"]))
    rows = []
    for (profile, codec, extension, lower), savings in sorted(groups.items()):
        rows.append({"profile": profile, "codec": codec, "type": extension, "band_lower_bytes": lower,
                     "size_band": BAND_LABELS[BANDS.index(lower)], "files": len(savings),
                     "files_grew": sum(value < 0 for value in savings), "median_saved_bytes": median(savings),
                     "min_saved_bytes": min(savings), "max_saved_bytes": max(savings), "total_saved_bytes": sum(savings)})
    write_rows(charts / "size_bands.csv", rows)


def thresholds(data, charts, source):
    release_rows = read_rows(data / "release_files.csv")
    rows = list(cutoff_rows(release_rows))
    write_rows(charts / "threshold.csv", rows)
    write_rows(charts / "saving_floor.csv", list(saving_floor_rows(release_rows)))
    selected = int(read_rows(data / "cutoff.csv")[0]["minimum_input_bytes"])
    subtitle = f"The release model on the right assumes identity for skipped sidecars. The dashed marker gives the {selected} B cutoff."
    fig, (samples, release) = figure("The cost of skipping small sidecars", subtitle, columns=2, width=11)
    for codec, level in DEFAULT.items():
        panel = [row for row in source if row["kind"] != "prefix" and row["codec"] == codec
                 and int(row["level"]) == level and int(row["input_bytes"])]
        samples.scatter([int(row["input_bytes"]) for row in panel],
                        [int(row["input_bytes"]) - int(row["output_bytes"]) for row in panel],
                        color=COLORS[codec], s=15, alpha=0.64, label=CODEC_NAMES[codec])
        profile = [row for row in rows if row["profile"] == "candidate-2" and row["codec"] == codec and row["minimum_input_bytes"]]
        release.plot([row["minimum_input_bytes"] for row in profile],
                     [row["positive_payload_loss_bytes"] / row["all_sidecar_bytes"] for row in profile],
                     color=COLORS[codec], marker="o", markersize=4)
    samples.axhline(0, linewidth=0.8, color="#465052")
    samples.set(xscale="log", xlabel="Original bytes", ylabel="Body bytes saved", title="Measured default levels")
    samples.set_yscale("symlog", linthresh=10)
    samples.set_ylim(-35, 1.3e6)
    samples.legend(loc="upper left", fontsize=8, frameon=False)
    release.set(xscale="log", xlabel="Minimum original size", ylabel="Positive payload loss (% of total)", title="Candidate on p120")
    release.set_xticks((128, 256, 512, 1024, 2048, 4096, 8192), ("128 B", "256 B", "512 B", "1 KiB", "2 KiB", "4 KiB", "8 KiB"))
    release.xaxis.set_minor_formatter(NullFormatter())
    release.yaxis.set_major_formatter(PercentFormatter(1))
    if selected:
        release.axvline(selected, linewidth=1, linestyle="--", color="#465052")
    save(fig, charts / "threshold.png")


def summarize(samples):
    wall = [float(row["wall_s"]) for row in samples]
    cpu = [float(row["user_s"]) + float(row["system_s"]) for row in samples]
    return {"accepted_runs": len(samples), "median_wall_s": median(wall), "min_wall_s": min(wall), "max_wall_s": max(wall),
            "median_cpu_s": median(cpu), "median_rss_kib": median(int(row["peak_rss_kib"]) for row in samples),
            "median_worker_peak_sample_bytes": median(int(row["worker_peak_sample_bytes"]) for row in samples)}


def run_groups(runs, phase):
    cells = defaultdict(list)
    for row in runs:
        if row["accepted"] == "1" and row["phase"] == phase:
            cells[row["cell"]].append(row)
    if not cells:
        raise ValueError(f"No accepted {phase} runs")
    return cells


def frontier(data, charts, source, runs):
    sizes = {(row["id"], row["codec"], int(row["level"])): int(row["output_bytes"]) for row in source}
    members = defaultdict(list)
    for row in read_rows(data / "cohorts.csv"):
        members[row["cohort"]].append(row["id"])
    aggregated = defaultdict(list)
    detail = []
    for cell, samples in sorted(run_groups(runs, "cohort").items()):
        cohort, label = cell.split("@")
        profile = [(codec, int(level)) for codec, level in zip(SUFFIXES, label.split("/")) if level != "-"]
        codec, level = profile[0] if profile else ("none", "")
        costs = summarize(samples)
        output = sum(sizes[fixture_id, codec, level] for fixture_id in members[cohort]) if profile else 0
        detail.append({"cohort": cohort, "codec": codec, "level": level, "files": len(members[cohort]),
                       "input_bytes": samples[0]["input_bytes"], "output_bytes": output, **costs})
        if profile:
            aggregated[codec, level].append((costs["median_cpu_s"], output, len(members[cohort])))
    write_rows(charts / "cohort_cost.csv", detail)
    candidates = {row["codec"]: int(row["level"]) for row in read_rows(data / "candidate.csv")}
    fig, axes = figure("Bytes and CPU across the same batches", "Each point sums output bytes and median one-worker CPU across eight groups. Labels give the default and candidate levels.")
    rows = []
    for axis, codec in zip(axes, SUFFIXES):
        points = []
        for (name, level), samples in sorted(aggregated.items()):
            if name == codec:
                points.append((level, sum(row[0] for row in samples), sum(row[1] for row in samples), sum(row[2] for row in samples)))
        best = [point for point in points if not any(other[1] <= point[1] and other[2] <= point[2] and other[1:3] != point[1:3] for other in points)]
        best.sort(key=lambda point: point[1])
        axis.plot([point[1] for point in best], [point[2] for point in best], color=COLORS[codec], linewidth=1.2)
        for level, cpu, output, files in points:
            point = level, cpu, output, files
            emphasized = level in (DEFAULT[codec], candidates[codec])
            axis.scatter(cpu, output, c=COLORS[codec], s=37 if emphasized else 18, alpha=1 if emphasized else 0.68)
            if emphasized:
                axis.annotate(f"{level}", (cpu, output), xytext=(3, 5), textcoords="offset points", fontsize=8)
            rows.append({"codec": codec, "level": level, "files": files, "output_bytes": output, "summed_median_cpu_s": cpu,
                         "on_frontier": int(point in best), "default": int(level == DEFAULT[codec]), "candidate": int(level == candidates[codec])})
        axis.set(title=CODEC_NAMES[codec], xlabel="CPU seconds", xscale="log")
        axis.xaxis.set_major_locator(LogLocator(base=10, subs=(1, 3)))
        axis.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
        axis.xaxis.set_minor_formatter(NullFormatter())
        axis.ticklabel_format(axis="y", style="plain")
        axis.yaxis.set_major_formatter(EngFormatter(unit="B"))
    axes[0].set_ylabel("Output bytes")
    write_rows(charts / "frontier.csv", rows)
    save(fig, charts / "frontier.png")


def deploy(charts, runs):
    groups = run_groups(runs, "release")
    if any(row["phase"] == "cutoff" and row["accepted"] == "1" for row in runs):
        groups.update(run_groups(runs, "cutoff"))
    names = ["default-1", "default-2", "default-4", "candidate-2", *sorted(set(groups) - {"default-1", "default-2", "default-4", "candidate-2"})]
    rows = []
    for name in names:
        samples = groups[name]
        rows.append({"profile": name, "threads": samples[0]["threads"], "levels_br_gz_zstd": samples[0]["levels_br_gz_zstd"],
                     "input_files": samples[0]["input_files"], **summarize(samples),
                     **{f"{codec}_bytes": samples[0][f"{codec}_bytes"] for codec in SUFFIXES}})
    write_rows(charts / "release.csv", rows)
    labels = ["Default\n1", "Default\n2", "Default\n4", "Candidate\n2"]
    labels.extend("Filtered\n2" for _ in names[4:])
    fig, axes = figure("Precompression cost on the p120 release", "No-cache trials. Medians of five accepted runs. Numbers below each profile give its worker count.", width=12)
    bars(axes[0], labels, [row["median_wall_s"] for row in rows], "Wall seconds")
    bars(axes[1], labels, [row["median_cpu_s"] for row in rows], "CPU seconds")
    bars(axes[2], labels, [row["median_rss_kib"] / 1024 for row in rows], "Peak process RSS (MiB)")
    save(fig, charts / "release.png")


def bars(axis, labels, values, units, whole_numbers=False):
    axis.bar(labels, values, color=["#006e62", "#2e8071", "#57a091", "#265cb0", "#9c3d66"][:len(labels)], width=0.70)
    axis.set_ylabel(units)
    axis.tick_params(axis="x", labelsize=7)
    for index, value in enumerate(values):
        if whole_numbers:
            label = f"{value:,}"
        else:
            label = f"{value:.3f}" if value < 0.1 else f"{value:.1f}"
        axis.annotate(label, (index, value), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)
    axis.set_ylim(0, max(values) * 1.18 or 1)


def caches(charts, runs):
    groups = run_groups(runs, "cache")
    names = ("empty", "warm", "changed")
    rows = []
    for name in names:
        samples = groups[name]
        for codec in SUFFIXES:
            if len({(row[f"{codec}_hits"], row[f"{codec}_misses"], row[f"{codec}_hit_input_bytes"]) for row in samples}) != 1:
                raise ValueError(f"Cache trials for {name}/{codec} started in different states")
        rows.append({"cache": name, "threads": samples[0]["threads"], **summarize(samples),
                     **{f"{codec}_{key}": samples[0][f"{codec}_{key}"] for codec in SUFFIXES for key in ("hits", "misses", "hit_input_bytes")}})
    write_rows(charts / "cache.csv", rows)
    fig, axes = figure("What the Compressor cache saves", "The default profile on two workers. Medians of three p120 runs per cache state.")
    labels = ("Empty", "Same release", "p118 → p120")
    bars(axes[0], labels, [row["median_wall_s"] for row in rows], "Wall seconds")
    bars(axes[1], labels, [row["median_cpu_s"] for row in rows], "CPU seconds")
    bars(axes[2], labels, [sum(int(row[f"{codec}_hits"]) for codec in SUFFIXES) for row in rows], "Restored sidecars", whole_numbers=True)
    save(fig, charts / "cache.png")


def render(data, charts):
    charts.mkdir(parents=True, exist_ok=True)
    source = read_rows(data / "bytes.csv")
    runs = read_rows(data / "runs.csv")
    level_curves(data, charts, source)
    thresholds(data, charts, source)
    frontier(data, charts, source, runs)
    deploy(charts, runs)
    caches(charts, runs)
