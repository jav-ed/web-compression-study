import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from design import SUFFIXES, sha256
from inputs import eligible, originals
from Trials.meter import measure_process

DECODERS = {"brotli": ("brotli", "-d", "-c"), "gzip": ("gzip", "-d", "-c"),
            "zstd": ("zstd", "-q", "-d", "-c")}
CACHE_NAMES = {"brotli": "Brotli", "gzip": "Gzip", "zstd": "Zstd"}


@dataclass(frozen=True)
class Profile:
    levels: dict
    threads: int = 1

    def label(self):
        return "/".join(str(self.levels[codec]) if codec in self.levels else "-" for codec in SUFFIXES)


def stage_tree(source, destination, minimum_size=0):
    destination.mkdir()
    for path in originals(source):
        if eligible(path) and path.stat().st_size < minimum_size:
            continue
        target = destination / path.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        os.link(path, target)


def compress(binary, stage, profile, log, cache=None):
    argv = [binary, "--dir", stage, "--threads", profile.threads, "--no-color"]
    argv.extend(("--no-cache",) if cache is None else ("--cache-dir", cache))
    for codec in SUFFIXES:
        if codec in profile.levels:
            argv.extend((f"--{codec}-level", profile.levels[codec]))
        else:
            argv.append(f"--no-{codec}")
    return measure_process(argv, log)


def sidecar(original, codec):
    return original.with_name(f"{original.name}.{SUFFIXES[codec]}")


def verify_decode(original, encoded, codec):
    argv = [*DECODERS[codec], str(encoded)]
    with original.open("rb") as expected, subprocess.Popen(argv, stdout=subprocess.PIPE) as decoder:
        while chunk := decoder.stdout.read(65536):
            if expected.read(len(chunk)) != chunk:
                decoder.kill()
                raise ValueError(f"Decoded bytes differ for {original} using {encoded}")
        if expected.read(1) or decoder.wait() != 0:
            raise ValueError(f"Incomplete or invalid sidecar {encoded} for {original}")


def verify_outputs(stage, profile, capture_hashes):
    from zstandard import get_frame_parameters

    inputs = [path for path in originals(stage) if eligible(path)]
    found = {path for path in stage.rglob("*") if path.is_file() and path.suffix[1:] in SUFFIXES.values()}
    expected = {sidecar(path, codec) for path in inputs for codec in profile.levels}
    if found != expected:
        raise ValueError(f"Sidecar set mismatch in {stage}: {sorted(expected - found)} missing, {sorted(found - expected)} unexpected")
    sizes = {codec: 0 for codec in SUFFIXES}
    rows = {}
    for path in inputs:
        for codec in profile.levels:
            output = sidecar(path, codec)
            verify_decode(path, output, codec)
            length = output.stat().st_size
            sizes[codec] += length
            window = ""
            if codec == "zstd":
                with output.open("rb") as stream:
                    window = get_frame_parameters(stream.read(18)).window_size
                if window > 8 * 1024**2:
                    raise ValueError(f"Zstd window exceeds RFC 9659's HTTP limit: {output}, {window} bytes")
            if capture_hashes:
                rows[path.relative_to(stage).as_posix(), codec] = {
                    "output_bytes": length, "output_sha256": sha256(output), "verified": 1, "zstd_window_bytes": window,
                }
    return sizes, rows, inputs


def keep_sidecar(stage, row, codec, level, target):
    original = stage / Path(row["path"]).name
    destination = target / codec / str(level) / f"{row['id']}.{SUFFIXES[codec]}"
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(sidecar(original, codec), destination)


def cache_metrics(stage, profile, log, enabled):
    fields = {f"{codec}_{key}": "" for codec in SUFFIXES for key in ("hits", "misses", "hit_input_bytes")}
    if not enabled:
        return fields
    text = log.read_text()
    for codec in profile.levels:
        name = CACHE_NAMES[codec]
        summary = re.search(rf"^[ \t]*{name}:[ \t]+(\d+) restored, (\d+) compressed now$", text, re.MULTILINE)
        if summary is None:
            raise ValueError(f"Missing {name} cache summary in {log}")
        hits, misses = (int(value) for value in summary.groups())
        restored = re.findall(rf"^\[{name}\] CACHE_HIT +(.+)$", text, re.MULTILINE)
        if hits != len(restored):
            raise ValueError(f"{name} cache hit log and count differ in {log}")
        fields.update({f"{codec}_hits": hits, f"{codec}_misses": misses,
                       f"{codec}_hit_input_bytes": sum((stage / path).stat().st_size for path in restored)})
    return fields
