#!/usr/bin/env python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Render the checked FreeCAD Pyboard carrier assembly for documentation."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import FreeCAD as App

freecad_root = os.environ.get("FREECAD_LOCAL_ROOT")
if freecad_root:
    sys.path.insert(0, f"{freecad_root}/usr/lib/freecad-python3/lib")

import Part  # noqa: F401

tool_root = Path(
    os.environ.get(
        "ANTENNA_COUPLER_TOOL_ROOT",
        "/mnt/eftx-data/cache/antenna-coupler-tools",
    )
)
sys.path.insert(
    0, str(tool_root / "python-eda" / "lib" / "python3.13" / "site-packages")
)

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


COLORS = {
    "CarrierPCB": "#075b31",
    "SocketY": "#111318",
    "SocketX": "#111318",
    "PyboardPCB": "#16884a",
    "PyboardUSB": "#b7bec6",
    "PyboardMicroSD": "#858d96",
    "PyboardMCU": "#111318",
    "PyboardIMU": "#15171a",
    "PyboardHeaders": "#101216",
    "PyboardPins": "#d4a62b",
    "J1": "#252b32",
    "F1": "#353b42",
    "Q1": "#15171a",
    "D1": "#7b3c19",
    "U6": "#222932",
    "U1": "#111216",
    "J2": "#20252b",
    "J3": "#20252b",
    "J4": "#20252b",
    "C1": "#d19a24",
    "C2": "#24486e",
    "C3": "#d19a24",
    "R13": "#b9904c",
    "R15": "#b9904c",
    "R16": "#b9904c",
}


def mesh_faces(obj, deflection=0.75):
    vertices, facets = obj.Shape.tessellate(deflection)
    placement = obj.getGlobalPlacement()
    points = []
    for vertex in vertices:
        point = placement.multVec(vertex)
        points.append((point.x, point.y, point.z))
    return [[points[index] for index in facet] for facet in facets]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    source = (
        root
        / "mechanical"
        / "native"
        / "pyboard-control-carrier-rev-b.FCStd"
    )
    document = App.openDocument(str(source))

    figure = plt.figure(figsize=(12, 7.5), facecolor="#091018")
    axes = figure.add_subplot(111, projection="3d")
    axes.set_facecolor("#091018")
    for obj in document.Objects:
        if not hasattr(obj, "Shape") or obj.Shape.isNull():
            continue
        mesh = Poly3DCollection(
            mesh_faces(obj),
            facecolor=COLORS.get(obj.Name, "#8e969f"),
            edgecolor="none",
            linewidth=0,
            alpha=(
                0.42
                if obj.Name == "CarrierPCB"
                else 0.70
                if obj.Name == "PyboardPCB"
                else 0.98
            ),
        )
        axes.add_collection3d(mesh)

    axes.set_xlim(0, 160)
    axes.set_ylim(0, 100)
    axes.set_zlim(0, 36)
    axes.set_box_aspect((160, 100, 48))
    axes.view_init(elev=55, azim=-61)
    axes.set_axis_off()
    axes.set_title(
        "AC-CTRL-F405 Rev B — verificação de envelopes e empilhamento",
        color="white",
        fontsize=14,
        pad=12,
    )
    figure.subplots_adjust(left=0, right=1, bottom=0, top=0.93)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(
        args.output,
        dpi=170,
        facecolor=figure.get_facecolor(),
    )
    plt.close(figure)
    App.closeDocument(document.Name)
    print(f"Rendered {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
