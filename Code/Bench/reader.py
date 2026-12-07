import hashlib
import http.client
import io
import json
import os
import shutil
import socket
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import zstandard

from decoder import decode
from design import DEFAULT, GENERATED, HTTP_IDS, ROOT, SUFFIXES, write_rows
from inputs import fetch

BCD_COMMIT = "d08cd268ded96f5603a324f0fe451e564ab2af9d"
BCD_SHA = "b2a5146a9ce7b737d7ec87e0fbe879463e7d1d21c2854f36405977df1d68f362"
BCD_PATH = "http/headers/Content-Encoding.json"
BCD_DATE = "2026-12-07"
CASES = {
    "omitted": None, "empty": "", "identity": "identity", "br": "br", "gzip": "gzip", "zstd": "zstd",
    "equal-br-first": "br, zstd, gzip", "equal-gzip-first": "gzip, zstd, br",
    "prefer-zstd": "br;q=0.5, gzip;q=0.6, zstd;q=1", "prefer-gzip": "gzip;q=1, br;q=0.5, zstd;q=0.2",
    "exclude-br": "br;q=0, zstd", "exclude-gzip": "gzip;q=0", "unsupported": "x-study",
}
PREFIXES = {"identity": (False, False), "dynamic": (True, False), "sidecars": (True, True),
            "sidecars-only": (False, True)}


def compatibility(data):
    source = f"https://raw.githubusercontent.com/mdn/browser-compat-data/{BCD_COMMIT}/{BCD_PATH}"
    path = GENERATED / "Downloads" / "content-encoding.json"
    fetch(path, source, BCD_SHA)
    headers = json.loads(path.read_text())["http"]["headers"]["Content-Encoding"]
    rows = []
    for encoding in ("br", "gzip", "zstd"):
        for browser, details in headers[encoding]["__compat"]["support"].items():
            statements = details if isinstance(details, list) else [details]
            for statement in statements:
                if statement == "mirror":
                    statement = {"version_added": "mirror"}
                rows.append({"encoding": encoding, "browser": browser, "version_added": statement["version_added"],
                             "version_removed": statement.get("version_removed", ""),
                             "partial_implementation": statement.get("partial_implementation", False),
                             "notes": json.dumps(statement.get("notes", ""), ensure_ascii=False),
                             "source_commit": BCD_COMMIT, "source_sha256": BCD_SHA, "read_date": BCD_DATE})
    write_rows(data / "browser_support.csv", rows)


def caddyfile(port, stages):
    config = ["{\n\tadmin off\n\tauto_https off\n}", f"http://127.0.0.1:{port} {{"]
    for prefix, (encode, precompressed) in PREFIXES.items():
        config.append(f"\thandle_path /{prefix}/* {{\n\t\troot * {json.dumps(str(stages[prefix]))}")
        if encode:
            config.append("\t\tencode zstd gzip")
        if precompressed:
            config.append("\t\tfile_server {\n\t\t\tprecompressed br zstd gzip\n\t\t}")
        else:
            config.append("\t\tfile_server")
        config.append("\t}")
    config.append("}")
    return "\n".join(config) + "\n"


def get(port, endpoint, encoding):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
    try:
        connection.putrequest("GET", endpoint, skip_accept_encoding=True)
        if encoding is not None:
            connection.putheader("Accept-Encoding", encoding)
        connection.endheaders()
        response = connection.getresponse()
        return response.status, response.getheader("Content-Encoding", ""), response.getheader("Vary", ""), response.read()
    finally:
        connection.close()


@contextmanager
def serve(config_root, stages, readiness):
    caddy = shutil.which("caddy")
    if caddy is None:
        raise FileNotFoundError("The loopback reader phase requires Caddy")
    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        port = reservation.getsockname()[1]
    config = config_root / "Caddyfile"
    config.write_text(caddyfile(port, stages))
    log = config_root / "caddy.log"
    environment = {**os.environ, "XDG_CONFIG_HOME": str(config_root / "Config"), "XDG_DATA_HOME": str(config_root / "State")}
    with log.open("wb") as stream:
        with subprocess.Popen([caddy, "run", "--config", config, "--adapter", "caddyfile"],
                              stdout=stream, stderr=stream, env=environment) as process:
            try:
                for _ in range(80):
                    if process.poll() is not None:
                        raise RuntimeError(f"Loopback Caddy exited: {log.read_text()}")
                    try:
                        status, *_ = get(port, readiness, None)
                    except ConnectionRefusedError:
                        time.sleep(0.05)
                        continue
                    if status != 200:
                        raise RuntimeError(f"Loopback readiness returned HTTP {status}: {log.read_text()}")
                    break
                else:
                    raise TimeoutError(f"Loopback Caddy did not start: {log.read_text()}")
                yield port
            finally:
                process.terminate()
                process.wait(timeout=5)


def staged_files(study, root):
    paths = {name: root / name for name in PREFIXES}
    for path in paths.values():
        path.mkdir()
    samples = {}
    for fixture_id in HTTP_IDS:
        source = ROOT / study.by_id[fixture_id]["path"]
        samples[fixture_id] = source, {suffix: study.kept / codec / str(DEFAULT[codec]) / f"{fixture_id}.{suffix}"
                                       for codec, suffix in SUFFIXES.items()}
        for prefix, (_, enabled) in PREFIXES.items():
            os.link(source, paths[prefix] / source.name)
            if not enabled:
                continue
            os.link(source, paths[prefix] / f"missing-{source.name}")
            for suffix, encoded in samples[fixture_id][1].items():
                os.link(encoded, paths[prefix] / f"{source.name}.{suffix}")
                if suffix != "gz":
                    os.link(encoded, paths[prefix] / f"missing-{source.name}.{suffix}")
    return paths, samples


def response_row(port, case, accept, setting, missing, fixture_id, source, encoded):
    filename = f"missing-{source.name}" if missing else source.name
    status, encoding, vary, body = get(port, f"/{setting}/{filename}", accept)
    if status != 200:
        raise ValueError(f"Unexpected HTTP {status} for {setting}/{filename}, Accept-Encoding={accept!r}")
    codecs = {"br": "brotli", "gzip": "gzip", "zstd": "zstd"}
    if encoding == "zstd":
        # Dynamic Zstd streams can omit the decoded length.
        with zstandard.ZstdDecompressor().stream_reader(io.BytesIO(body)) as stream:
            decoded = stream.read(source.stat().st_size + 1)
    else:
        decoded = decode(codecs[encoding], body) if encoding else body
    if decoded != source.read_bytes():
        raise ValueError(f"HTTP response bytes changed for {filename}, {setting}, {case}")
    suffix = SUFFIXES[codecs[encoding]] if encoding else ""
    available = PREFIXES[setting][1] and suffix in encoded and not (missing and suffix == "gz")
    match = bool(available and encoded[suffix].read_bytes() == body)
    return {"configuration": setting, "id": fixture_id, "missing_gzip_sidecar": int(missing),
            "case": case, "accept_encoding_present": int(accept is not None), "accept_encoding": accept or "",
            "status": status, "content_encoding": encoding, "vary": vary, "original_bytes": len(decoded),
            "body_bytes": len(body), "body_sha256": hashlib.sha256(body).hexdigest(),
            "matches_staged_sidecar": int(match), "decoded_matches_original": 1}


def measure_reader(study):
    compatibility(study.data)
    study.blocks.before()
    rows = []
    with TemporaryDirectory(prefix="caddy-", dir=study.work) as temp:
        root = Path(temp)
        paths, samples = staged_files(study, root)
        readiness = f"/identity/{samples[HTTP_IDS[0]][0].name}"
        with serve(root, paths, readiness) as port:
            for fixture_id, (source, encoded) in samples.items():
                for setting in ("identity", "dynamic", "sidecars"):
                    for case, accept in CASES.items():
                        rows.append(response_row(port, case, accept, setting, False, fixture_id, source, encoded))
                for setting in ("sidecars", "sidecars-only"):
                    for case in ("gzip", "prefer-gzip", "equal-gzip-first"):
                        rows.append(response_row(port, case, CASES[case], setting, True, fixture_id, source, encoded))
    write_rows(study.data / "http.csv", rows)
    print(f"Caddy comparison: {len(rows)} responses decoded and verified.", flush=True)
