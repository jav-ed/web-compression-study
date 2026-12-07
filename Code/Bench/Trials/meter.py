import os
import signal
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from resource import RUSAGE_SELF, getrusage

CGROUP = Path("/sys/fs/cgroup") / next(
    line.split(":", 2)[2].lstrip("/") for line in Path("/proc/self/cgroup").read_text().splitlines() if line.startswith("0::")
)
TICKS = os.sysconf("SC_CLK_TCK")
CAP = 3 * 1024**3
MAX_TRIAL = 85
BLOCK_LIMIT = 195
QUIET_LOAD = 3.25
QUIET_PRESSURE = 15.0
EXTERNAL_CORES = 1.0
MIN_HOST_AVAILABLE_KIB = 1024**2


def cgroup_int(name):
    return int((CGROUP / name).read_text().strip())


def worker_limit():
    value = (CGROUP / "memory.max").read_text().strip()
    return CAP if value == "max" else min(CAP, int(value))


def read_pressure(kind):
    line = Path(f"/proc/pressure/{kind}").read_text().splitlines()[0].split()
    fields = dict(item.split("=", 1) for item in line[1:])
    return float(fields["avg10"]), int(fields["total"])


def sample():
    with Path("/proc/stat").open() as source:
        cpu = [int(value) for value in source.readline().split()[1:]]
    available = next(int(line.split()[1]) for line in Path("/proc/meminfo").read_text().splitlines()
                     if line.startswith("MemAvailable:"))
    load = Path("/proc/loadavg").read_text().split()[:3]
    fields = {
        "load1": float(load[0]), "load5": float(load[1]), "load15": float(load[2]),
        "busy_ticks": sum(cpu[index] for index in (0, 1, 2, 5, 6)),
        "iowait_ticks": cpu[4], "steal_ticks": cpu[7], "worker_bytes": cgroup_int("memory.current"),
        "host_available_kib": available,
    }
    for kind in ("cpu", "io", "memory"):
        avg10, total = read_pressure(kind)
        fields[f"{kind}_psi10"] = avg10
        fields[f"{kind}_psi_us"] = total
    return fields


class Blocks:
    def __init__(self):
        self.started = time.monotonic()
        self.number = 1

    def before(self):
        if time.monotonic() - self.started >= BLOCK_LIMIT:
            print(f"Block {self.number} finished. Pausing for 12 seconds.", flush=True)
            time.sleep(12)
            self.started = time.monotonic()
            self.number += 1
        quiet_deadline = time.monotonic() + 180
        while True:
            state = sample()
            reasons = quiet_reasons(state)
            if not reasons:
                return
            if time.monotonic() >= quiet_deadline:
                raise RuntimeError(f"Host stayed busy for three minutes: {', '.join(reasons)}")
            print(f"Waiting for g12: {', '.join(reasons)}", flush=True)
            time.sleep(10)


def quiet_reasons(state):
    reasons = []
    if state["load1"] >= QUIET_LOAD:
        reasons.append(f"load1={state['load1']}")
    for kind in ("cpu", "io", "memory"):
        if state[f"{kind}_psi10"] >= QUIET_PRESSURE:
            reasons.append(f"{kind} pressure={state[f'{kind}_psi10']}%")
    if state["worker_bytes"] >= worker_limit() * 0.75:
        reasons.append(f"worker resident charge={state['worker_bytes']} bytes")
    if state["host_available_kib"] < MIN_HOST_AVAILABLE_KIB:
        reasons.append(f"host available={state['host_available_kib']} KiB")
    return reasons


def summarize(started, wall, user, system, rss, before, after, worker_peak, status, interruption=""):
    cores = max(0, (after["busy_ticks"] - before["busy_ticks"]) / TICKS - user - system) / wall
    steal = (after["steal_ticks"] - before["steal_ticks"]) / TICKS / wall
    io_pressure = (after["io_psi_us"] - before["io_psi_us"]) / 1e6 / wall
    reasons = quiet_reasons(before)
    if wall >= 0.25:
        if cores > EXTERNAL_CORES:
            reasons.append(f"estimated background CPU {cores:.2f} cores")
        if steal > 0.20:
            reasons.append(f"CPU steal {steal:.2f} cores")
        if io_pressure > 0.20:
            reasons.append(f"I/O pressure {io_pressure:.1%} of wall")
    if interruption:
        reasons.append(interruption)
    if status:
        reasons.append(f"exit status {status}")
    return {"started_utc": started, "wall_s": f"{wall:.9f}", "user_s": f"{user:.6f}",
            "system_s": f"{system:.6f}", "peak_rss_kib": rss, "worker_peak_sample_bytes": worker_peak,
            "external_cores_estimate": f"{cores:.4f}", "exit_status": status, "reject_reason": "; ".join(reasons),
            **{f"before_{key}": value for key, value in before.items()},
            **{f"after_{key}": value for key, value in after.items()}}


def measure_process(argv, log):
    command = str(argv[0])
    arguments = [str(argument) for argument in argv]
    before = sample()
    started = datetime.now(timezone.utc).isoformat()
    with log.open("wb") as stream:
        actions = [(os.POSIX_SPAWN_DUP2, stream.fileno(), descriptor) for descriptor in (1, 2)]
        start = time.monotonic()
        pid = os.posix_spawn(command, arguments, os.environ, file_actions=actions)
        done = threading.Event()
        peaks = [before["worker_bytes"]]
        interruptions = []
        watcher = threading.Thread(target=watch, args=(pid, start, done, peaks, interruptions))
        watcher.start()
        try:
            _, status, usage = os.wait4(pid, 0)
            wall = time.monotonic() - start
        finally:
            done.set()
            watcher.join()
    after = sample()
    return summarize(started, wall, usage.ru_utime, usage.ru_stime, usage.ru_maxrss, before, after,
                     max(*peaks, after["worker_bytes"]), os.waitstatus_to_exitcode(status), ", ".join(interruptions))


def watch(pid, start, done, peaks, interruptions):
    limit = worker_limit()
    while not done.wait(0.025):
        current = cgroup_int("memory.current")
        peaks[0] = max(peaks[0], current)
        if current >= limit * 0.85:
            interruptions.append(f"worker reached 85% of {limit} bytes")
        if time.monotonic() - start >= MAX_TRIAL:
            interruptions.append(f"trial exceeded {MAX_TRIAL} seconds")
        if interruptions:
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            return


def measure_call(work):
    before = sample()
    started = datetime.now(timezone.utc).isoformat()
    usage_before = getrusage(RUSAGE_SELF)
    start = time.monotonic()
    work()
    wall = time.monotonic() - start
    usage_after = getrusage(RUSAGE_SELF)
    after = sample()
    return summarize(started, wall, usage_after.ru_utime - usage_before.ru_utime,
                     usage_after.ru_stime - usage_before.ru_stime, usage_after.ru_maxrss,
                     before, after, max(before["worker_bytes"], after["worker_bytes"]), 0)
