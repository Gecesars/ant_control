#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail

project_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$project_root"
script="$project_root/mechanical/source/generate_mechanical.py"
exec "$project_root/tools/freecadcmd.sh" \
    -c "import runpy; runpy.run_path(r'$script', run_name='__main__')"
