#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail

project_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tool_root=${ANTENNA_COUPLER_TOOL_ROOT:-/mnt/eftx-data/cache/antenna-coupler-tools}
sdk_root=${PICO_SDK_PATH:-"$tool_root/pico-sdk-2.3.0"}
compiler_root=${ARM_GNU_TOOLCHAIN_ROOT:-"$tool_root/arm-gnu-toolchain-15.2.rel1-x86_64-arm-none-eabi"}

test -f "$sdk_root/external/pico_sdk_import.cmake"
test -x "$compiler_root/bin/arm-none-eabi-gcc"

export PICO_SDK_PATH="$sdk_root"
export PATH="$compiler_root/bin:$PATH"

cmake \
    -S "$project_root/firmware" \
    -B "$project_root/build/pico" \
    -G Ninja \
    -DCOUPLER_BUILD_PICO=ON \
    -DCOUPLER_BUILD_TESTS=OFF \
    -DPICO_BOARD=pico
cmake --build "$project_root/build/pico"

echo "Pico firmware: $project_root/build/pico/antenna_coupler.uf2"
