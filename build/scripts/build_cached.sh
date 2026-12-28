#!/usr/bin/env bash
# Use an existing volePSI installation. All paths are resolved from the repository.
set -euo pipefail
cd "$(dirname "$0")/../.."
: "${VOLEPSI_PREFIX:?Set VOLEPSI_PREFIX to the installed volePSI prefix}"
prefix=$(cd "$VOLEPSI_PREFIX" && pwd -P)
test -r "$prefix/include/volePSI/config.h"
test -r "$prefix/lib/cmake/volePSI/volePSIConfig.cmake"
cmake -S . -B build/native -DCMAKE_PREFIX_PATH="$prefix" \
  -DvolePSI_DIR="$prefix/lib/cmake/volePSI" -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_TESTING="${BUILD_TESTING:-ON}"
cmake --build build/native -j"${JOBS:-3}"
build/native/main -h
