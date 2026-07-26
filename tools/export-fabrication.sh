#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail

project_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
output_root="$project_root/hardware/fabrication"

mkdir -p "$output_root"
cd "$project_root"

for target in rf control control-pyboard; do
    case "$target" in
        rf)
            stem=antenna-coupler-rf
            source_dir=hardware/rf-board
            ;;
        control)
            stem=antenna-coupler-control
            source_dir=hardware/control-board
            ;;
        control-pyboard)
            stem=antenna-coupler-control-pyboard
            source_dir=hardware/control-board-pyboard
            ;;
    esac
    board="$source_dir/$stem.kicad_pcb"
    schematic="$source_dir/$stem.kicad_sch"
    output="$output_root/$target"

    if [[ -d "$output" ]]; then
        find "$output" -mindepth 1 -type f -delete
        find "$output" -mindepth 1 -type d -empty -delete
    fi
    mkdir -p "$output/gerber"

    ./tools/kicad-cli.sh pcb export gerbers \
        -o "$output/gerber" \
        -l F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts \
        --subtract-soldermask \
        --precision 6 \
        "$board"
    ./tools/kicad-cli.sh pcb export drill \
        -o "$output/gerber" \
        --format excellon \
        --excellon-units mm \
        --excellon-separate-th \
        --generate-map \
        --map-format pdf \
        "$board"
    ./tools/kicad-cli.sh pcb export ipcd356 \
        -o "$output/$stem.ipc" "$board"
    ./tools/kicad-cli.sh pcb export pos \
        -o "$output/$stem-position.csv" \
        --side both --format csv --units mm --exclude-dnp \
        "$board"
    ./tools/kicad-cli.sh pcb export pdf \
        -o "$output/$stem-assembly.pdf" \
        -l F.Fab,F.SilkS,Edge.Cuts \
        --mode-single --black-and-white --sketch-pads-on-fab-layers \
        "$board"
    ./tools/kicad-cli.sh sch export pdf \
        -o "$output/$stem-schematic.pdf" \
        --black-and-white "$schematic"
    ./tools/kicad-cli.sh sch export bom \
        -o "$output/$stem-kicad-bom.csv" \
        --fields 'Reference,Value,Footprint,${QUANTITY},${DNP}' \
        --labels 'Refs,Value,Footprint,Qty,DNP' \
        --group-by 'Value,Footprint' \
        --sort-field Reference --sort-asc --exclude-dnp \
        "$schematic"
done

python3 tools/create_fabrication_manifest.py
echo "Fabrication outputs written to $output_root"
