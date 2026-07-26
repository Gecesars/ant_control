#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail

project_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tool_root=${ANTENNA_COUPLER_TOOL_ROOT:-/mnt/eftx-data/cache/antenna-coupler-tools}
eda_site="$tool_root/python-eda/lib/python3.13/site-packages"
work="$project_root/build/readme-images"
output="$project_root/docs/images"

mkdir -p "$work" "$output"
find "$work" -mindepth 1 -type f -delete

schematic_image() {
    local source=$1
    local stem=$2
    "$project_root/tools/kicad-cli.sh" sch export pdf \
        --black-and-white --exclude-drawing-sheet \
        -o "$work/$stem.pdf" "$source"
    pdftoppm -png -singlefile -r 200 \
        "$work/$stem.pdf" "$work/$stem" >/dev/null 2>&1
    PYTHONPATH="$eda_site${PYTHONPATH:+:$PYTHONPATH}" \
        python3 "$project_root/tools/crop-white-image.py" \
        "$work/$stem.png" "$output/$stem.png" --padding 70
}

layout_image() {
    local source=$1
    local stem=$2
    "$project_root/tools/kicad-cli.sh" pcb export svg \
        --mode-single -o "$work/$stem.svg" \
        -l F.Cu,B.Cu,F.SilkS,Edge.Cuts \
        --fit-page-to-board --exclude-drawing-sheet "$source"
    ffmpeg -hide_banner -loglevel error -y \
        -i "$work/$stem.svg" \
        -vf "scale=1600:-1:flags=lanczos" -frames:v 1 "$output/$stem.png"
}

render_board() {
    local source=$1
    local stem=$2
    "$project_root/tools/kicad-cli.sh" pcb render \
        -o "$output/$stem.png" -w 1400 -h 900 \
        --quality high --floor --perspective --rotate 325,0,25 "$source"
}

schematic_image \
    "$project_root/hardware/control-board/antenna-coupler-control.kicad_sch" \
    01-pico-schematic
layout_image \
    "$project_root/hardware/control-board/antenna-coupler-control.kicad_pcb" \
    02-pico-pcb-layout
render_board \
    "$project_root/hardware/control-board/antenna-coupler-control.kicad_pcb" \
    03-pico-pcb-3d

schematic_image \
    "$project_root/hardware/control-board-pyboard/antenna-coupler-control-pyboard.kicad_sch" \
    04-pyboard-schematic
layout_image \
    "$project_root/hardware/control-board-pyboard/antenna-coupler-control-pyboard.kicad_pcb" \
    05-pyboard-pcb-layout
PYTHONPATH="$eda_site${PYTHONPATH:+:$PYTHONPATH}" \
    "$project_root/tools/freecadcmd.sh" \
    -c "import runpy, sys; sys.argv=[r'render_pyboard_carrier.py', r'$output/06-pyboard-pcb-3d.png']; runpy.run_path(r'$project_root/mechanical/source/render_pyboard_carrier.py', run_name='__main__')"

schematic_image \
    "$project_root/hardware/rf-board/antenna-coupler-rf.kicad_sch" \
    07-rf-schematic
layout_image \
    "$project_root/hardware/rf-board/antenna-coupler-rf.kicad_pcb" \
    08-rf-pcb-layout
render_board \
    "$project_root/hardware/rf-board/antenna-coupler-rf.kicad_pcb" \
    09-rf-pcb-3d

PYTHONPATH="$eda_site${PYTHONPATH:+:$PYTHONPATH}" \
    "$project_root/tools/freecadcmd.sh" \
    -c "import runpy, sys; sys.argv=[r'render_assembly.py', r'$output/10-enclosure-freecad-3d.png']; runpy.run_path(r'$project_root/mechanical/source/render_assembly.py', run_name='__main__')"

count=$(find "$output" -maxdepth 1 -type f -name '*.png' | wc -l)
if [[ "$count" -ne 10 ]]; then
    echo "expected 10 README images, found $count" >&2
    exit 1
fi
echo "Generated 10 README images in $output"
