#!/usr/bin/env python3
"""Recount the submitted 26 files, including pure line or block comments."""
import csv
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["path","physical","nonblank","comment_only","code","inline"])
total = [0]*5
for folder in ("src/circuit","src/common","src/lowMC","src/mpso","src/shuffle","test/testcase"):
    for f in sorted((root/folder).iterdir(), key=lambda path: path.name):
        if folder == "test/testcase" and f.name != "Beaver_test.cpp":
            continue
        if f.suffix not in (".cpp",".h"):
            continue
        lines = f.read_text(encoding="utf-8").splitlines()
        nonblank = comments = mixed = 0
        inside = False
        for raw in lines:
            if not raw.strip():
                continue
            nonblank += 1
            s = re.sub(r'"(?:\\.|[^"\\])*"', '"s"', raw)
            has_code, has_comment = False, inside
            while s:
                if inside:
                    left, sep, s = s.partition("*/")
                    inside = not sep
                else:
                    tok = re.search(r"//|/\*", s)
                    if not tok:
                        has_code |= bool(s.strip())
                        break
                    has_comment = True
                    has_code |= bool(s[:tok.start()].strip())
                    if tok[0] == "//":
                        break
                    inside, s = True, s[tok.end():]
            comments += has_comment and not has_code
            mixed += has_comment and has_code
        counts = [len(lines), nonblank, comments, nonblank-comments, mixed]
        total = [a+b for a,b in zip(total, counts)]
        out.writerow([f.relative_to(root).as_posix(), *counts])
out.writerow(["ALL", *total])
