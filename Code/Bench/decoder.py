import zlib
from importlib.metadata import version

import brotli
import zstandard

from design import DECODE_IDS, DEFAULT, ROOT, SUFFIXES, append_row, read_rows, sha256
from Trials.measure import repeated
from Trials.meter import measure_call

REFERENCE = {"brotli": 6, "gzip": 6, "zstd": 3}
VERSIONS = {"brotli": f"Brotli {version('brotli')}", "gzip": f"zlib {zlib.ZLIB_RUNTIME_VERSION}",
            "zstd": f"python-zstandard {version('zstandard')} (Zstd {'.'.join(map(str, zstandard.ZSTD_VERSION))})"}


def decode(codec, encoded):
    if codec == "brotli":
        return brotli.decompress(encoded)
    if codec == "gzip":
        return zlib.decompress(encoded, wbits=31)
    if codec == "zstd":
        return zstandard.ZstdDecompressor().decompress(encoded)
    raise ValueError(f"Unsupported decoder {codec}")


def measure_decode(study):
    output = study.data / "decode.csv"
    rows = read_rows(output) if output.exists() else []
    verified = {(row["id"], row["codec"], int(row["level"])): row for row in read_rows(study.data / "bytes.csv")}
    cells = {}
    for fixture_id in DECODE_IDS:
        original = (ROOT / study.by_id[fixture_id]["path"]).read_bytes()
        for codec, suffix in SUFFIXES.items():
            for level in (REFERENCE[codec], DEFAULT[codec]):
                path = study.kept / codec / str(level) / f"{fixture_id}.{suffix}"
                row = verified[fixture_id, codec, level]
                if row["verified"] != "1" or sha256(path) != row["output_sha256"]:
                    raise ValueError(f"Decode timing requires the verified stream {path}")
                encoded = path.read_bytes()
                if decode(codec, encoded) != original:
                    raise ValueError(f"The in-process decoder disagrees with the original {fixture_id}")
                cells[fixture_id, codec, level] = encoded, len(original)
    for repetition, (fixture_id, codec, level) in repeated(cells, 5, 126):
        matching = [row for row in rows if (row["id"], row["codec"], int(row["level"])) == (fixture_id, codec, level)]
        if sum(int(row["accepted"]) for row in matching) > repetition:
            continue
        encoded, decoded_length = cells[fixture_id, codec, level]
        repeats = max(3, (64 * 1024**2) // decoded_length)

        def batch():
            for _ in range(repeats):
                result = decode(codec, encoded)
                if len(result) != decoded_length:
                    raise ValueError(f"Decoder length changed for {fixture_id}/{codec}/{level}")

        for attempt in range(len(matching) + 1, 21):
            study.blocks.before()
            timing = measure_call(batch)
            accepted = int(not timing["reject_reason"])
            row = {"id": fixture_id, "codec": codec, "level": level, "library": VERSIONS[codec],
                   "attempt": attempt, "accepted": accepted, "batch_decodes": repeats,
                   "encoded_bytes": len(encoded), "decoded_bytes": decoded_length, **timing}
            append_row(output, row)
            rows.append(row)
            if accepted:
                break
            print(f"Rejected decode {fixture_id}/{codec}/{level}: {timing['reject_reason']}", flush=True)
        else:
            raise RuntimeError(f"Twenty attempts are recorded for decode {fixture_id}/{codec}/{level}")
    print(f"Decoder comparison: {sum(int(row['accepted']) for row in rows)} accepted batches.", flush=True)
