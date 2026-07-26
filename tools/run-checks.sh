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
python3 tools/generate_pyboard_bom.py
python3 tools/validate_bom.py \
    hardware/bom/antenna-coupler-pyboard-v1.1.csv \
    --rf-netlist build/kicad/rf.xml \
    --control-netlist build/kicad/pyboard.xml
python3 -m compileall -q firmware/pyboard
python3 tools/check_doc_links.py
./tools/freecadcmd.sh \
    -c "import runpy; runpy.run_path(r'$PWD/mechanical/source/validate_pyboard_carrier.py', run_name='__main__')"
./tools/build-firmware.sh
