#!/usr/bin/env bash
set -euo pipefail
umask 077
ulimit -c 0
root=$PWD
exe=${MPSU_EXE:-"$root/build/native/main"}
exe=$(realpath "$exe")
work=$(mktemp -d)
python3 -B test/testcase/run_mpsu.py --samples "$work/demo"
cd "$work/demo"
mkdir sc triple
"$exe" -psu -k 3 -nn 10 -nt 1 -genSC -in P1.csv

run_three() {
  local phase=$1
  shift
  local pids=() r pid status=0
  for r in 0 1 2; do
    timeout 240 "$exe" -psu -k 3 -nn 10 -nt 1 -r "$r" \
      -in "P$((r+1)).csv" "$@" >"$phase-$r.log" 2>&1 &
    pids+=("$!")
  done
  for pid in "${pids[@]}"; do wait "$pid" || status=1; done
  return "$status"
}
run_three offline -genTriple
ls -l sc triple
run_three online -genBase -ip 127.0.0.1:10000
tail -n 1 online-0.log

python3 - <<'PY'
import pathlib, re
p = pathlib.Path
ref = set().union(*(set(p(f"P{i}.csv").read_text().splitlines()) for i in (1,2,3)))
logs = [p(f"online-{i}.log").read_text() for i in range(3)]
found = re.findall(r"^[0-9a-fA-F]{32}$", logs[0], re.M)
assert not any("fake triples" in t.lower() for t in logs)
assert len(found) == len(ref) == 1026
assert set(x.lower() for x in found) == ref
assert logs[0].splitlines()[-1] == "union size: 1026"
print("PASS  exact union = 1026")
PY
cd "$root"
