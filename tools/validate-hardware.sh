#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail

project_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tool_root=${ANTENNA_COUPLER_TOOL_ROOT:-/mnt/eftx-data/cache/antenna-coupler-tools}
kicad_root="$tool_root/kicad/root"
eda_site="$tool_root/python-eda/lib/python3.13/site-packages"
report_dir="$project_root/build/kicad"

export PYTHONPATH="$eda_site:$kicad_root/usr/lib/python3/dist-packages${PYTHONPATH:+:$PYTHONPATH}"
export LD_LIBRARY_PATH="$kicad_root/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

mkdir -p "$report_dir"
cd "$project_root"

for target in rf control pyboard; do
    case "$target" in
        rf)
            project=antenna-coupler-rf
            directory=hardware/rf-board
            ;;
        control)
            project=antenna-coupler-control
            directory=hardware/control-board
            ;;
        pyboard)
            project=antenna-coupler-control-pyboard
            directory=hardware/control-board-pyboard
            ;;
    esac
    schematic="$directory/$project.kicad_sch"
    board="$directory/$project.kicad_pcb"
    xml="$report_dir/$target.xml"

    ./tools/kicad-cli.sh sch erc \
        --severity-all --exit-code-violations \
        -o "$report_dir/$target-final-erc.rpt" "$schematic"
    ./tools/kicad-cli.sh pcb drc \
        --severity-all --exit-code-violations \
        -o "$report_dir/$target-final-drc.rpt" "$board"
    ./tools/kicad-cli.sh sch export netlist \
        --format kicadxml -o "$xml" "$schematic"
    python3 hardware/scripts/validate_net_consistency.py "$xml" "$board"
done

echo "KiCad ERC, DRC and net consistency (RF, Pico and Pyboard): PASS"
