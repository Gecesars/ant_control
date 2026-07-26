#!/usr/bin/env python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Render an exploded isometric image from the native FreeCAD assembly."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import FreeCAD as App

freecad_root = os.environ.get("FREECAD_LOCAL_ROOT")
if freecad_root:
    sys.path.insert(0, f"{freecad_root}/usr/lib/freecad-python3/lib")

import Part  # noqa: F401 - registers Part::Feature before opening the document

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
    "EnclosureBase": ("#9aa1a8", 0.12),
    "Lid": ("#c5cbd0", 0.28),
    "RFBoardEnvelope": ("#126b36", 0.94),
    "DetectorShield": ("#b3bac0", 0.46),
    "ControlTray": ("#8b9299", 0.62),
    "ControlBoardEnvelope": ("#12572f", 0.96),
    "EncoderKnob": ("#22252a", 0.98),
    "DisplayBezel": ("#1c1f23", 0.98),
    "CableClamp": ("#34383d", 0.98),
}


def transformed_mesh(obj, deflection=2.0):
    vertices, facets = obj.Shape.tessellate(deflection)
    placement = obj.getGlobalPlacement()
    shift_z = 78.0 if obj.Name == "Lid" else 0.0
    points = []
    for vertex in vertices:
        point = placement.multVec(vertex)
        points.append((point.x, point.y, point.z + shift_z))
    return [[points[index] for index in facet] for facet in facets]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[2]
    document = App.openDocument(
        str(root / "mechanical" / "native" / "antenna-coupler-assembly.FCStd")
    )

    figure = plt.figure(figsize=(12, 7.4), facecolor="#0b1118")
    axes = figure.add_subplot(111, projection="3d")
    axes.set_facecolor("#0b1118")

    for obj in document.Objects:
        if not hasattr(obj, "Shape") or obj.Shape.isNull():
            continue
        color, alpha = COLORS.get(obj.Name, ("#8f969c", 0.8))
        faces = transformed_mesh(obj)
        mesh = Poly3DCollection(
            faces,
            facecolor=color,
            edgecolor="none",
            linewidth=0,
            alpha=alpha,
        )
        axes.add_collection3d(mesh)

    axes.set_xlim(0, 380)
    axes.set_ylim(0, 280)
    axes.set_zlim(0, 215)
    axes.set_box_aspect((380, 280, 215))
    axes.view_init(elev=25, azim=-58)
    axes.set_axis_off()
    axes.set_title(
        "antenna-coupler — estrutura mecânica FreeCAD (vista explodida)",
        color="white",
        fontsize=13,
        pad=10,
    )
    figure.subplots_adjust(left=0, right=1, bottom=0, top=0.94)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(args.output, dpi=160, facecolor=figure.get_facecolor())
    plt.close(figure)
    App.closeDocument(document.Name)
    print(f"Rendered {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
