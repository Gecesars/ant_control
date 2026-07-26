#!/usr/bin/env python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Generate the dimensional Pyboard v1.1 STEP model used by KiCad."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import FreeCAD as App

freecad_root = os.environ.get("FREECAD_LOCAL_ROOT")
if freecad_root:
    sys.path.insert(0, f"{freecad_root}/usr/lib/freecad-python3/lib")

import Part
import Mesh


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "hardware" / "libraries" / "AC_RF.3dshapes"


def add_feature(document, name, label, shape, color):
    feature = document.addObject("Part::Feature", name)
    feature.Label = label
    feature.Shape = shape
    if feature.ViewObject is not None:
        feature.ViewObject.ShapeColor = color
    return feature


def main() -> int:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    document = App.newDocument("PyboardV11")

    board = Part.makeBox(33.0, 41.9, 1.6, App.Vector(-16.5, -20.95, 0))
    board_feature = add_feature(
        document, "Board", "Pyboard v1.1 PCB envelope", board, (0.08, 0.38, 0.18)
    )

    header_features = []
    for side, x in (("Y", -15.24), ("X", 15.24)):
        body = Part.makeBox(
            2.5, 40.0, 2.3, App.Vector(x - 1.25, -20.0, 1.6)
        )
        header_features.append(
            add_feature(
                document,
                f"{side}Header",
                f"{side} 1x16 header",
                body,
                (0.08, 0.08, 0.08),
            )
        )
        pins = None
        for index in range(16):
            pin = Part.makeCylinder(
                0.32,
                5.0,
                App.Vector(x, -19.05 + index * 2.54, -1.6),
            )
            pins = pin if pins is None else pins.fuse(pin)
        header_features.append(
            add_feature(
                document,
                f"{side}Pins",
                f"{side} header pins",
                pins,
                (0.78, 0.61, 0.12),
            )
        )

    usb_shell = Part.makeBox(8.0, 6.2, 3.0, App.Vector(-4.0, -24.2, 1.6))
    usb_feature = add_feature(
        document, "MicroUSB", "Micro-USB connector", usb_shell, (0.68, 0.70, 0.72)
    )
    sd_shell = Part.makeBox(13.5, 15.0, 1.8, App.Vector(-6.75, 3.5, -1.8))
    sd_feature = add_feature(
        document, "MicroSD", "microSD socket", sd_shell, (0.55, 0.57, 0.60)
    )
    mcu = Part.makeBox(10.0, 10.0, 1.2, App.Vector(-5.0, -7.0, 1.6))
    mcu_feature = add_feature(
        document, "STM32F405", "STM32F405RG package", mcu, (0.07, 0.07, 0.07)
    )

    document.recompute()
    model_features = [
        board_feature,
        *header_features,
        usb_feature,
        sd_feature,
        mcu_feature,
    ]
    Part.export(model_features, str(OUTPUT / "Pyboard_v1.1.step"))
    Mesh.export(model_features, str(OUTPUT / "Pyboard_v1.1.wrl"))
    print(f"Generated {OUTPUT / 'Pyboard_v1.1.step'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
