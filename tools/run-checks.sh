#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail

project_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$project_root"

cmake -S firmware -B build/host -G Ninja \
    -DCOUPLER_BUILD_PICO=OFF -DCOUPLER_BUILD_TESTS=ON
cmake --build build/host
ctest --test-dir build/host --output-on-failure
python3 simulation/tuner_model.py --self-test
./tools/validate-hardware.sh
python3 tools/validate_bom.py \
    hardware/bom/antenna-coupler-rev-a.csv \
    --rf-netlist build/kicad/rf.xml \
    --control-netlist build/kicad/control.xml
python3 tools/check_doc_links.py
./tools/build-firmware.sh
