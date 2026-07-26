#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail

project_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tool_root=${ANTENNA_COUPLER_TOOL_ROOT:-/mnt/eftx-data/cache/antenna-coupler-tools}

printf 'project=%s\n' "$project_root"
printf 'filesystem='
findmnt -T "$project_root" -n -o SOURCE,FSTYPE,AVAIL,USE%

for command_name in cmake ninja python3 git; do
    command -v "$command_name" >/dev/null
    "$command_name" --version | head -n 1
done

test -x "$tool_root/kicad/root/usr/bin/kicad-cli"
test -x "$tool_root/freecad/root/usr/lib/freecad/bin/freecadcmd-python3"
test -x "$tool_root/arm-gnu-toolchain-15.2.rel1-x86_64-arm-none-eabi/bin/arm-none-eabi-gcc"
test -f "$tool_root/pico-sdk-2.3.0/pico_sdk_init.cmake"
printf 'KiCad='
"$project_root/tools/kicad-cli.sh" version 2>/dev/null
printf 'FreeCAD='
"$project_root/tools/freecadcmd.sh" --version
printf 'Arm GNU='
"$tool_root/arm-gnu-toolchain-15.2.rel1-x86_64-arm-none-eabi/bin/arm-none-eabi-gcc" \
    --version | head -n 1
printf 'Pico SDK='
git -C "$tool_root/pico-sdk-2.3.0" describe --tags --always
if [[ -x "$tool_root/github-cli/bin/gh" ]]; then
    printf 'GitHub CLI='
    "$tool_root/github-cli/bin/gh" --version | head -n 1
fi
