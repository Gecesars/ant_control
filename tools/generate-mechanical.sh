#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail

project_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$project_root"
assembly_script="$project_root/mechanical/source/generate_mechanical.py"
pyboard_script="$project_root/mechanical/source/generate_pyboard_model.py"
carrier_script="$project_root/mechanical/source/generate_pyboard_carrier_assembly.py"
"$project_root/tools/freecadcmd.sh" \
    -c "import runpy; runpy.run_path(r'$assembly_script', run_name='__main__')"
"$project_root/tools/freecadcmd.sh" \
    -c "import runpy; runpy.run_path(r'$pyboard_script', run_name='__main__')"
"$project_root/tools/freecadcmd.sh" \
    -c "import runpy; runpy.run_path(r'$carrier_script', run_name='__main__')"
