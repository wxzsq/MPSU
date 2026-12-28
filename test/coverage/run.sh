#!/usr/bin/env bash
# Compile in a new directory so previous .gcda data cannot affect the counters.
set -euo pipefail
umask 077
ulimit -c 0
cd "$(dirname "$0")/../.."
mkdir -p build
out=$(mktemp -d "$PWD/build/coverage.XXXXXX")
echo "Reports: $out"
cmake -S build/cmake/offline -B "$out" -DCMAKE_CXX_COMPILER="${CXX:-g++-11}" \
    -DFOCAL_COMPAT="${FOCAL_COMPAT:-OFF}" -DCOVERAGE=ON >"$out/configure.log"
cmake --build "$out" -j"${JOBS:-3}" >"$out/build.log"
# gcov may report absent .gcda for units that have not been executed yet.
collect() {
    python3 test/coverage/collect.py "$out" >"$out/$1.csv" 2>"$out/$1.stderr"
    tail -1 "$out/$1.csv"
}
for name in unit components; do
    python3 - "$out/$name" <<'PY' | tee "$out/$name.txt"
import subprocess, sys, tempfile
with tempfile.TemporaryDirectory() as d:
    subprocess.run([sys.argv[1]], check=True, cwd=d, timeout=180)
PY
    if [[ "$name" == unit ]]; then collect ut; else collect module; fi
done
python3 -B test/testcase/run_mpsu.py --exe "$out/main" | tee "$out/coverage-smoke.txt"
collect combined
