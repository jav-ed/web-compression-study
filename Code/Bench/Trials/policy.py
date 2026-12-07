from collections import defaultdict

from design import CURRENT, SUFFIXES, read_rows, write_rows
from inputs import stage_release
from Trials.compression import Profile, stage_tree

SIZE_CUTOFFS = (0, 128, 256, 512, 1024, 2048, 4096, 8192)
MAX_PAYLOAD_LOSS = 0.001


def cutoff_rows(release_rows):
    groups = defaultdict(list)
    for row in release_rows:
        groups[row["cell"], row["codec"]].append((int(row["input_bytes"]), int(row["output_bytes"])))
    for (profile, codec), files in sorted(groups.items()):
        original_sidecars = sum(encoded for _, encoded in files)
        for cutoff in SIZE_CUTOFFS:
            skipped = [(size, encoded) for size, encoded in files if size < cutoff]
            yield {"profile": profile, "codec": codec, "minimum_input_bytes": cutoff,
                   "files": len(files), "sidecars_skipped": len(skipped),
                   "sidecar_bytes_removed": sum(encoded for _, encoded in skipped),
                   "net_payload_delta_bytes": sum(size - encoded for size, encoded in skipped),
                   "positive_payload_loss_bytes": sum(max(size - encoded, 0) for size, encoded in skipped),
                   "all_sidecar_bytes": original_sidecars}


def saving_floor_rows(release_rows):
    groups = defaultdict(list)
    for row in release_rows:
        groups[row["cell"], row["codec"]].append((int(row["input_bytes"]), int(row["output_bytes"])))
    for (profile, codec), files in sorted(groups.items()):
        for floor in (0, 32, 128):
            skipped = [(size, encoded) for size, encoded in files if size - encoded < floor]
            yield {"profile": profile, "codec": codec, "minimum_saving_bytes": floor, "files": len(files),
                   "sidecars_skipped": len(skipped), "stored_bytes_removed": sum(encoded for _, encoded in skipped),
                   "net_payload_delta_bytes": sum(size - encoded for size, encoded in skipped),
                   "positive_payload_loss_bytes": sum(max(size - encoded, 0) for size, encoded in skipped)}


def measure_cutoff(study):
    projected = list(cutoff_rows(read_rows(study.data / "release_files.csv")))
    by_cutoff = defaultdict(list)
    for row in projected:
        if row["profile"] == "candidate-2":
            by_cutoff[row["minimum_input_bytes"]].append(row)
    for cutoff, rows in by_cutoff.items():
        if {row["codec"] for row in rows} != set(SUFFIXES):
            raise ValueError(f"Candidate release data lacks a codec at cutoff {cutoff}")
    allowed = [cutoff for cutoff, rows in by_cutoff.items() if all(
        row["sidecars_skipped"] and row["positive_payload_loss_bytes"] <= MAX_PAYLOAD_LOSS * row["all_sidecar_bytes"]
        for row in rows
    )]
    selected = max(allowed, default=0)
    write_rows(study.data / "cutoff.csv", [{**row, "positive_loss_limit_fraction": MAX_PAYLOAD_LOSS}
                                           for row in by_cutoff[selected]])
    print(f"Candidate minimum original size: {selected} bytes.", flush=True)
    if not selected:
        return
    source = stage_release(study.release_root, CURRENT)
    levels = {row["codec"]: int(row["level"]) for row in read_rows(study.data / "candidate.csv")}
    for repetition in range(5):
        study.repeat("cutoff", f"candidate-2-{selected}B", Profile(levels, 2),
                     lambda stage: stage_tree(source, stage, minimum_size=selected), repetition)
