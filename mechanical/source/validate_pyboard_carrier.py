#!/usr/bin/env python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Validate the dimensional and collision assumptions of the Pyboard carrier."""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import FreeCAD as App

freecad_root = os.environ.get("FREECAD_LOCAL_ROOT")
if freecad_root:
    sys.path.insert(0, f"{freecad_root}/usr/lib/freecad-python3/lib")

import Part  # noqa: F401


ROOT = Path(__file__).resolve().parents[2]
SOURCE = (
    ROOT
    / "mechanical"
    / "native"
    / "pyboard-control-carrier-rev-b.FCStd"
)


def close(actual: float, expected: float, tolerance: float = 0.02) -> bool:
    return abs(actual - expected) <= tolerance


def main() -> int:
    document = App.openDocument(str(SOURCE))
    objects = {obj.Name: obj for obj in document.Objects}
    required = {
        "CarrierPCB",
        "SocketY",
        "SocketX",
        "PyboardPCB",
        "PyboardMCU",
        "PyboardIMU",
        "J1",
        "J2",
        "J3",
        "J4",
        "U1",
    }
    missing = sorted(required - objects.keys())
    if missing:
        raise RuntimeError(f"missing assembly objects: {', '.join(missing)}")

    carrier = objects["CarrierPCB"].Shape
    bounds = carrier.BoundBox
    expected_volume = (
        160.0 * 100.0 * 1.6
        - 4 * math.pi * 1.6**2 * 1.6
    )
    checks = {
        "carrier width": close(bounds.XLength, 160.0),
        "carrier depth": close(bounds.YLength, 100.0),
        "carrier thickness": close(bounds.ZLength, 1.6),
        "four M3 clearance holes": close(
            carrier.Volume,
            expected_volume,
            tolerance=0.2,
        ),
    }

    module = objects["PyboardPCB"].Shape.BoundBox
    checks.update(
        {
            "Pyboard rotated X envelope": close(module.XLength, 41.9),
            "Pyboard rotated Y envelope": close(module.YLength, 33.0),
            "Pyboard X placement": close(module.Center.x, 60.0),
            "Pyboard Y placement": close(module.Center.y, 58.0),
            "Pyboard carrier height": close(module.ZMin, 7.0),
            "SocketY reaches module": close(
                objects["SocketY"].Shape.BoundBox.ZMax,
                module.ZMin,
            ),
            "SocketX reaches module": close(
                objects["SocketX"].Shape.BoundBox.ZMax,
                module.ZMin,
            ),
        }
    )

    for name, obj in objects.items():
        if name == "CarrierPCB" or not hasattr(obj, "Shape"):
            continue
        item_bounds = obj.Shape.BoundBox
        checks[f"{name} inside carrier X"] = (
            item_bounds.XMin >= -0.02 and item_bounds.XMax <= 160.02
        )
        checks[f"{name} inside carrier Y"] = (
            item_bounds.YMin >= -0.02 and item_bounds.YMax <= 100.02
        )

    pyboard_names = {
        name
        for name in objects
        if name.startswith("Pyboard") or name.startswith("Socket")
    }
    fixed_names = {
        "J1", "F1", "Q1", "D1", "U6", "U1", "J2", "J3", "J4",
        "C1", "C2", "C3", "R13", "R15", "R16",
    }
    pyboard_union = None
    for name in pyboard_names:
        shape = objects[name].Shape
        pyboard_union = (
            shape if pyboard_union is None else pyboard_union.fuse(shape)
        )
    for name in fixed_names:
        overlap = pyboard_union.common(objects[name].Shape).Volume
        checks[f"Pyboard clears {name}"] = overlap < 0.001

    failures = sorted(name for name, passed in checks.items() if not passed)
    App.closeDocument(document.Name)
    if failures:
        raise RuntimeError(
            "Pyboard carrier validation failed: " + ", ".join(failures)
        )
    print(
        "Pyboard carrier mechanical validation: PASS "
        f"({len(checks)} dimensional/collision checks)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
