import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUTS = ROOT / "Inputs"
GENERATED = ROOT / "Generated"
CURRENT = "2026-12-07_p120_bac6eb75"
PREVIOUS = "2026-11-27_p118_d551d238"
COMMIT = "f6f6757ae8381d045504d1103f42e9973e7265ef"
BINARY = Path.home() / ".local/share/web-compression-study/compressor"
BINARY_HASH = "ee7a27421cfc61ed6251c3b3c625ed14d9be37c75598a8047712ff15e29ecb8e"

SUFFIXES = {"brotli": "br", "gzip": "gz", "zstd": "zst"}
EXTENSIONS = set("html css js mjs cjs svg xml json txt wasm".split())
LEVELS = {"brotli": range(12), "gzip": range(1, 13), "zstd": range(1, 23)}
TIMED = {
    "brotli": (0, 4, 6, 9, 10, 11),
    "gzip": (1, 3, 6, 9, 12),
    "zstd": (1, 3, 6, 9, 15, 19, 22),
}
DEFAULT = {"brotli": 11, "gzip": 12, "zstd": 19}
PRIMARY = ("html", "css", "js", "svg")
BANDS = (0, 256, 1024, 8192, 65536, 524288, 2097152)
BAND_LABELS = ("<256 B", "256 B–1 KiB", "1–8 KiB", "8–64 KiB", "64–512 KiB", "512 KiB–2 MiB")
LADDER_SIZES = (512, 1024, 4096, 16384, 65536, 262144, 1048576)
DECODE_IDS = ("html-404-en", "css-posts", "echarts")
HTTP_IDS = ("robots", "html-404-en")


def sha256(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def band_of(size):
    for lower, upper in zip(BANDS, BANDS[1:]):
        if lower <= size < upper:
            return lower
    raise ValueError(f"Fixture has {size} bytes, outside the published size bands")


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def write_rows(path, rows):
    if not rows:
        raise ValueError(f"No rows for {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def append_row(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists()
    if exists:
        with path.open(newline="", encoding="utf-8") as source:
            if next(csv.reader(source)) != list(row):
                raise ValueError(f"CSV schema changed for existing journal {path}")
    with path.open("a", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=row.keys(), lineterminator="\n")
        if not exists:
            writer.writeheader()
        writer.writerow(row)
