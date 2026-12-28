"""Run one Linux Vec3 comparison. Launch from the repository root."""

import itertools
import json
import os
import platform
from pathlib import Path
import statistics
import struct
import subprocess
import time

RUST = "1.91.1"
ROOT = Path(__file__).resolve().parent
BIN = ROOT / "bin"
OUT = ROOT / "out"
N = 32768
PASSES = 256
PROGRAMS = ["wide", "rust", "baseline"]
# All six permutations twice: 12 measured runs per variant.
ORDERS = list(itertools.permutations(PROGRAMS)) * 2


def reference():
    """Integer arithmetic gives an independent answer for the timed inputs."""
    p = [((i*17+11)%251-125, (i*19+23)%239-119, (i*29+7)%233-116)
         for i in range(N)]
    result = 0
    for shift in range(1, PASSES+1):
        for i, (a, b, c) in enumerate(p):
            x, y, z = p[(i+shift) % N]
            result += b*z - c*y + 3*(c*x - a*z) + 7*(a*y - b*x)
    return struct.unpack("<Q", struct.pack("<d", float(result)))[0]


def command(*args):
    return subprocess.check_output(args, text=True).strip()


def measured(args, cwd):
    # GNU time measures the whole process, including setup, output and teardown.
    timer = OUT / "resource.txt"
    cmd = ["/usr/bin/time", "-o", str(timer), "-f", "%U %S %M", *args]
    start = time.perf_counter_ns()
    output = subprocess.check_output(cmd, text=True, cwd=cwd)
    wall = time.perf_counter_ns() - start
    user, system, rss = timer.read_text().split()
    return output, dict(wall_ns=wall, user_s=float(user), system_s=float(system),
                        max_rss_kib=int(rss))


def run_one(name, oracle):
    text, stats = measured([str(BIN / name)], ROOT)
    checksum, elapsed, correct = map(int, text.split())
    if checksum != oracle or elapsed <= 0 or not 0 <= correct <= 1024:
        raise RuntimeError(f"{name}: invalid result {text!r}, expected bits {oracle}")
    if name != "baseline" and correct != 1024:
        raise RuntimeError(f"{name}: orientation regression: {correct}/1024")
    return dict(variant=name, kernel_ns=elapsed, winding_hits=correct,
                checksum_bits=str(checksum), **stats)


def summary(rows):
    result = {}
    for name in PROGRAMS:
        part = [row for row in rows if row["variant"] == name]
        ns = [r["kernel_ns"] for r in part]
        med = statistics.median(ns)
        if len({r["winding_hits"] for r in part}) != 1:
            raise RuntimeError(f"{name}: unstable winding result")
        result[name] = dict(samples=len(ns), median_ns=med,
                            mad_ns=statistics.median(abs(x-med) for x in ns),
                            winding_hits=part[0]["winding_hits"])
    return result


def main():
    BIN.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    os.environ["BLOOD_CPU"] = "x86-64-v3"
    os.environ["BLOOD_OFFLINE"] = "1"
    cpu = next(line.split(":", 1)[1].strip() for line in
               Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name"))
    host = dict(cpu=cpu, system=platform.platform(), os=platform.freedesktop_os_release()["PRETTY_NAME"],
                cores_available=len(os.sched_getaffinity(0)), blood=command("blood", "--version"),
                clang=command("clang", "--version").splitlines()[0],
                rust=command("rustc", "+"+RUST, "--version"), revision=command("git", "rev-parse", "HEAD"))
    if not host["blood"].startswith("blood 0.0.25 "):
        raise RuntimeError(host["blood"])
    builds = {}
    for name in PROGRAMS:
        if name == "rust":
            args = ["rustc", "+"+RUST, "--edition=2021", "-C", "opt-level=3",
                    "-C", "overflow-checks=yes", "-C", "target-cpu=x86-64-v3",
                    "rust/cross.rs", "-o", "bin/rust"]
            cwd = ROOT
        else:
            args = ["blood", "build", "--release", name+".main", "-o", "../bin/"+name]
            cwd = ROOT / "blood"
        output, stats = measured(args, cwd)
        if output.strip():
            print(output.strip())
        builds[name] = dict(command=args, cwd=str(cwd.relative_to(ROOT)), **stats)
    oracle = reference()
    # Verify the checksum before accepting any timings, then warm up once more.
    for name in PROGRAMS + PROGRAMS[::-1]:
        run_one(name, oracle)
    rows = [run_one(name, oracle) for order in ORDERS for name in order]
    receipt = dict(schema=1, host=host, build=builds, operations=N*PASSES,
                   warmups=2, samples=rows, summary=summary(rows))
    (OUT / "cross.json").write_text(json.dumps(receipt, indent=2)+"\n")
    for key, value in receipt.items():
        print("RECEIPT", key, json.dumps(value, separators=(",", ":")))


if __name__ == "__main__":
    main()
