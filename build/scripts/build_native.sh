#!/usr/bin/env bash
# Standard network build, using the copy of volepsi bundled with 47-MPSU.
set -euo pipefail
cd "$(dirname "$0")/../.."
export CXX=${CXX:-g++-11}
export CC=${CC:-gcc-11}
prefix="$PWD/libvolepsi"
jobs=${JOBS:-3}
vendor=supply-chain/third-party/volepsi
cmake -S "$vendor" -B "$vendor/out/build/linux" -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$prefix" -DFETCH_AUTO=ON -DVOLE_PSI_STD_VER=20 \
    -DVOLE_PSI_ENABLE_BOOST=ON -DVOLE_PSI_ENABLE_GMW=ON \
    -DVOLE_PSI_ENABLE_CPSI=OFF -DVOLE_PSI_ENABLE_OPPRF=OFF
cmake --build "$vendor/out/build/linux" -j"$jobs"
cmake --install "$vendor/out/build/linux"
install -Dm644 "$vendor/out/build/linux"/volePSI/config.h "$prefix/include/volePSI/config.h"
VOLEPSI_PREFIX="$prefix" JOBS="$jobs" bash build/scripts/build_cached.sh
