#!/usr/bin/env python3
"""Run the submitted MPSU CLI on synthetic CSVs only, with an exact union oracle."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess as sp
import tempfile
import time


def require(condition, why):
    if not condition:
        raise ValueError(why)


def parse_csv(path, n):
    """Repository convention: unsigned 64-bit value in the low half of a block."""
    require(path.suffix == ".csv", "extension")
    rows = path.read_bytes().split(b"\n")
    if rows and rows[-1] == b"":
        rows.pop()
    require(len(rows) == n, "wrong row count")
    require(all(re.fullmatch(b"0{16}[0-9a-fA-F]{16}", x) for x in rows), "format")
    values = {int(x, 16) for x in rows}
    require(len(values) == n, "duplicate input")
    return values


def samples(folder, n, case):
    offsets = {"overlap": [0, 1, 2], "same": [0, 0, 0], "disjoint": [0, n, 2*n],
               "high": [2**64 - n - 2, 2**64 - n - 1, 2**64 - n]}
    paths = []
    for role, start in enumerate(offsets[case], 1):
        f = folder / ("P%d.csv" % role)
        with f.open("x", encoding="ascii", newline="\n") as out:
            out.writelines("%032x\n" % i for i in range(start, start + n))
        paths.append(f)
    return paths


def group(cwd, label, commands):
    """Reap only the subprocesses created here, including on timeout or Ctrl+C."""
    procs, handles = [], []
    start = time.monotonic()
    try:
        for i, cmd in enumerate(commands):
            h = (cwd / ("%s-P%d.log" % (label, i+1))).open("x")
            handles.append(h)
            procs.append(sp.Popen(cmd, cwd=cwd, stdout=h, stderr=sp.STDOUT))
        for p in procs:
            require(p.wait(timeout=max(1, 240 - time.monotonic() + start)) == 0,
                    label + " process failed")
    finally:
        for p in procs:
            if p.poll() is None:
                p.kill()
            p.wait()
        for h in handles:
            h.close()
    ms = (time.monotonic() - start) * 1000
    logs = [Path(h.name).read_text(errors="replace") for h in handles]
    for log in logs:
        require(not re.search(r"fake triple|error opening|failed|wrong idx|terminate called",
                              log, re.I), label + " error or fallback")
    return logs, round(ms, 2)


def measure(exe, cwd, case, lg, nt):
    n = 1 << lg
    (cwd / "sc").mkdir()
    (cwd / "triple").mkdir()
    csvs = samples(cwd, n, case)
    ref = set().union(*(parse_csv(f, n) for f in csvs))
    cmd = [str(exe), "-psu", "-k", "3", "-nn", str(lg), "-nt", str(nt)]
    roles = [cmd + ["-r", str(i), "-in", f.name] for i, f in enumerate(csvs)]
    # The current CLI parses -in even for steps that do not consume CSV data.
    sc, sc_ms = group(cwd, "sc", [cmd + ["-genSC", "-in", csvs[0].name]])
    require("generate sc done" in sc[0], "SC completion")
    for i, width in enumerate([36, 52, 36], 1):
        f = cwd / ("sc/sc_3_%d_P%d" % (2*n, i))
        require(f.stat().st_size == width * 2 * n, "SC size")
    triple, tri_ms = group(cwd, "triple", [r + ["-genTriple"] for r in roles])
    require("generate triples done" in triple[0], "triple completion")
    expected_size = ((n+127)//128) * 64 * (20*30 + 127-lg)
    for i in range(1, 4):
        for j in range(1, 4):
            if i != j:
                f = cwd / ("triple/triple_3_%d_P%d%d" % (n, i, j))
                require(f.stat().st_size == expected_size, "triple size")
    logs, wall = group(cwd, "online", [r + ["-genBase", "-ip", "127.0.0.1:10000"]
                                        for r in roles])
    found = re.findall(r"^[0-9a-fA-F]{32}$", logs[0], re.M)
    reported = re.findall(r"^union size: (\d+)$", logs[0], re.M)
    require(reported == [str(len(ref))], "reported union size: " + repr(reported))
    require(len(found) == len(ref) and {int(x, 16) for x in found} == ref,
            "element mismatch or duplicate")
    for other in logs[1:]:
        require(not re.search(r"^(?:[0-9a-fA-F]{32}|union size: .+)$", other, re.M),
                "non-leader result")
    comm = [float(re.search(r"P%d communication cost = ([\d.]+) MB" % i, log)[1])
            for i, log in enumerate(logs, 1)]
    end = float(re.search(r"^end\s+([\d.]+)", logs[0], re.M)[1])
    print("PASS  %-8s  k=3  n=%d  nt=%d  SC=3  triples=6  union=%d  exact=yes"
          % (case, n, nt, len(found)), flush=True)
    print("      P1 end=%.1f ms  P1/P2/P3 MiB=%s" % (end, "/".join(map(str, comm))))
    return dict(case=case, k=3, n=n, nt=nt, expected=len(ref), actual=len(found),
                exact=True, sc_wall_ms=sc_ms, triple_wall_ms=tri_ms, online_wall_ms=wall,
                p1_end_ms=end, endpoint_MiB=comm, per_triple_file_bytes=expected_size)


def main():
    os.umask(0o077)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--exe", type=Path, default=Path("build/native/main"))
    ap.add_argument("--lg", type=int, choices=[10, 14], default=10)
    ap.add_argument("--threads", type=int, choices=[1, 4], default=1)
    ap.add_argument("--case", choices=["overlap", "disjoint", "same", "high"], default="overlap")
    ap.add_argument("--json", type=Path, help="new output path for the summary")
    ap.add_argument("--samples", type=Path, help="only create three CSVs in a new directory")
    a = ap.parse_args()
    if a.samples:
        a.samples.mkdir(parents=True, exist_ok=False)
        samples(a.samples, 1 << a.lg, a.case)
        return
    exe = a.exe.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="mpsu-check-") as tmp:
        result = measure(exe, Path(tmp), a.case, a.lg, a.threads)
    if a.json:
        with a.json.open("x") as f:
            json.dump(result, f, indent=2)
            f.write("\n")


if __name__ == "__main__":
    main()
