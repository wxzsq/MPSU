#!/usr/bin/env python3
"""GCC 11 line counts on the submitted application .cpp files, including zeros."""
import csv
import gzip
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
build = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root / "build/cov"
files = sorted(f for sub in ("common", "lowMC", "circuit", "mpso", "shuffle")
               for f in (root / "src" / sub).glob("*.cpp"))
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["source", "hit", "executable", "percent"])
total = hit = 0
for f in files:
    target = "main" if f.name=="main.cpp" else "protocol"
    obj, = (build / "CMakeFiles" / (target+".dir")).rglob(f.name+".gcno")
    with tempfile.TemporaryDirectory() as td:
        sp.run([os.environ.get("GCOV","gcov-11"), "-j", str(obj)],
               cwd=td, check=True, stdout=sp.DEVNULL)
        artifact, = Path(td).glob("*.gcov.json.gz")
        with gzip.open(artifact) as fh:
            info = json.load(fh)
        lines = {}
        for unit in info["files"]:
            if (Path(info["current_working_directory"]) / unit["file"]).resolve() != f:
                continue
            for x in unit["lines"]:
                number = x["line_number"]
                lines[number] = max(lines.get(number, 0), x["count"])
        if not lines:
            raise RuntimeError("No counters for "+str(f))
        covered = sum(x>0 for x in lines.values())
        hit += covered
        total += len(lines)
        writer.writerow([f.relative_to(root).as_posix(), covered, len(lines), "%.2f"%(100*covered/len(lines))])
writer.writerow(["ALL", hit, total, "%.2f"%(100*hit/total)])
