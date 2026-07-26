#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail

project_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tool_root=${ANTENNA_COUPLER_TOOL_ROOT:-/mnt/eftx-data/cache/antenna-coupler-tools}
kicad_root="$tool_root/kicad/root"
eda_site="$tool_root/python-eda/lib/python3.13/site-packages"
route_dir="$project_root/build/freerouting"

export PYTHONPATH="$eda_site:$kicad_root/usr/lib/python3/dist-packages${PYTHONPATH:+:$PYTHONPATH}"
export LD_LIBRARY_PATH="$kicad_root/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
mkdir -p "$route_dir"

route_board() {
    local board_path=$1
    local stem=$2
    local kind=$3
    local dsn="$route_dir/$stem.dsn"
    local ses="$route_dir/$stem.ses"
    local passes=8
    if [[ "$kind" == control_pyboard ]]; then
        # Thick Rev-B control routing benefits from two additional bounded
        # search passes before the deterministic residual-connection pass.
        passes=4
    fi

    python3 "$project_root/hardware/scripts/specctra_io.py" export "$board_path" "$dsn"
    "$project_root/tools/freerouting.sh" \
        -de "$dsn" \
        -do "$ses" \
        -l en \
        -mp "$passes" \
        --gui.enabled=false \
        --router.optimizer.enabled=false
    python3 "$project_root/hardware/scripts/specctra_io.py" import "$board_path" "$ses"
    python3 "$project_root/hardware/scripts/complete_routes.py" "$kind" "$board_path"
    python3 "$project_root/hardware/scripts/finalize_board.py" "$board_path"
    # Cleanup can remove an unused generated SMD escape. Recheck residual
    # connectivity after that decision and route from the actual SMD pad if
    # Freerouting had depended on the discarded spur.
    python3 "$project_root/hardware/scripts/complete_routes.py" "$kind" "$board_path"
    python3 "$project_root/hardware/scripts/finalize_board.py" "$board_path"
    "$project_root/tools/fill-zones.sh" "$board_path"
}

selection=${1:-all}
if [[ "$selection" == "all" || "$selection" == "rf" ]]; then
    route_board \
        "$project_root/hardware/rf-board/antenna-coupler-rf.kicad_pcb" \
        antenna-coupler-rf \
        rf
fi
if [[ "$selection" == "all" || "$selection" == "control" ]]; then
    route_board \
        "$project_root/hardware/control-board/antenna-coupler-control.kicad_pcb" \
        antenna-coupler-control \
        control
fi
if [[ "$selection" == "all" || "$selection" == "pyboard" ]]; then
    route_board \
        "$project_root/hardware/control-board-pyboard/antenna-coupler-control-pyboard.kicad_pcb" \
        antenna-coupler-control-pyboard \
        control_pyboard
fi
if [[ "$selection" != "all" && "$selection" != "rf" && "$selection" != "control" && "$selection" != "pyboard" ]]; then
    echo "usage: $0 [all|rf|control|pyboard]" >&2
    exit 2
fi
