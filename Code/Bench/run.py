import argparse
import fcntl
import os
import sys
from pathlib import Path

from design import BINARY, BINARY_HASH, GENERATED, ROOT, sha256
from inputs import prepare
from Trials.measure import Study

PHASES = ("prepare", "bytes", "timing", "release", "cache", "cutoff", "reader", "decode", "charts")


def arguments():
    parser = argparse.ArgumentParser(description="Run the pinned Web Compression Study on Linux.")
    parser.add_argument("--phase", nargs="+", choices=PHASES, default=PHASES)
    parser.add_argument("--binary", type=Path, default=BINARY)
    # No default: the release trees live on the owner's server, and a public script names no server path.
    parser.add_argument("--release-root", type=Path, help="folder holding the two release trees named in Inputs/releases.csv; every phase except charts needs it")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "Data")
    parser.add_argument("--charts-dir", type=Path, default=ROOT / "Charts")
    return parser.parse_args()


def main():
    options = arguments()
    if os.getpriority(os.PRIO_PROCESS, 0) != 19:
        raise RuntimeError("Run the study with nice -n 19 ionice -c 3 uv run --locked python Code/Bench/run.py")
    GENERATED.mkdir(exist_ok=True)
    with (GENERATED / "study.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(options)


def run(options):
    if options.phase == ["charts"]:
        from charts import render
        render(options.data_dir, options.charts_dir)
        return
    if options.release_root is None:
        raise SystemExit(f"--release-root is required for the phases {options.phase}: pass the folder that holds the two release trees named in Inputs/releases.csv. Only '--phase charts' runs without it.")
    binary = options.binary.resolve(strict=True)
    if sha256(binary) != BINARY_HASH:
        raise ValueError(f"Compressor build mismatch: expected SHA-256 {BINARY_HASH} for {binary}")
    fixtures = prepare(options.release_root)
    study = Study(binary, options.release_root, options.data_dir, fixtures)
    methods = {"bytes": study.byte_sweep, "timing": study.corpus_timing, "release": study.full_release, "cache": study.cache}
    for phase in options.phase:
        print(f"Starting {phase}.", flush=True)
        if phase in methods:
            methods[phase]()
        elif phase == "cutoff":
            from Trials.policy import measure_cutoff
            measure_cutoff(study)
        elif phase == "decode":
            from decoder import measure_decode
            measure_decode(study)
        elif phase == "reader":
            from reader import measure_reader
            measure_reader(study)
        elif phase == "charts":
            from charts import render
            render(options.data_dir, options.charts_dir)
    print("Requested phases complete.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError, OSError) as exc:
        sys.exit(f"Study stopped: {exc}")
