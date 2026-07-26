#!/usr/bin/env python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Generate the checked Pyboard Rev-B carrier assembly in FreeCAD and STEP."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import FreeCAD as App

freecad_root = os.environ.get("FREECAD_LOCAL_ROOT")
if freecad_root:
    sys.path.insert(0, f"{freecad_root}/usr/lib/freecad-python3/lib")

import Part


ROOT = Path(__file__).resolve().parents[2]
NATIVE = ROOT / "mechanical" / "native"
STEP = ROOT / "mechanical" / "step"
PYBOARD_STEP = (
    ROOT
    / "hardware"
    / "libraries"
    / "AC_RF.3dshapes"
    / "Pyboard_v1.1.step"
)


def add_feature(document, name, label, shape, color):
    feature = document.addObject("Part::Feature", name)
    feature.Label = label
    feature.Shape = shape
    if feature.ViewObject is not None:
        feature.ViewObject.ShapeColor = color
    return feature


def centered_box(
    width: float,
    depth: float,
    height: float,
    x: float,
    y: float,
    z: float,
):
    return Part.makeBox(
        width,
        depth,
        height,
        App.Vector(x - width / 2, y - depth / 2, z),
    )


def main() -> int:
    if not PYBOARD_STEP.exists():
        raise FileNotFoundError(
            f"{PYBOARD_STEP} is missing; run generate_pyboard_model.py first"
        )
    NATIVE.mkdir(parents=True, exist_ok=True)
    STEP.mkdir(parents=True, exist_ok=True)
    document = App.newDocument("PyboardControlCarrierRevB")

    carrier = Part.makeBox(160.0, 100.0, 1.6)
    for x, y in ((5, 5), (155, 5), (5, 95), (155, 95)):
        carrier = carrier.cut(
            Part.makeCylinder(1.6, 1.6, App.Vector(x, y, 0))
        )
    features = [
        add_feature(
            document,
            "CarrierPCB",
            "AC-CTRL-F405 Rev B 160 x 100 mm carrier",
            carrier,
            (0.05, 0.34, 0.16),
        )
    ]

    # A1 is exactly at (60, 58), rotated 90 degrees on the KiCad PCB.
    # The 5.4 mm socket stack keeps the Pyboard pins clear of the carrier.
    for name, y in (("SocketY", 42.76), ("SocketX", 73.24)):
        features.append(
            add_feature(
                document,
                name,
                "Pyboard 1x16 female socket",
                centered_box(40.0, 2.5, 5.4, 60.0, y, 1.6),
                (0.06, 0.06, 0.07),
            )
        )

    def place_pyboard(shape):
        shape.rotate(
            App.Vector(0, 0, 0),
            App.Vector(0, 0, 1),
            90,
        )
        shape.translate(App.Vector(60.0, 58.0, 7.0))
        return shape

    pyboard_parts = [
        (
            "PyboardPCB",
            "Pyboard v1.1 PCB",
            Part.makeBox(
                33.0,
                41.9,
                1.6,
                App.Vector(-16.5, -20.95, 0),
            ),
            (0.10, 0.44, 0.22),
        ),
        (
            "PyboardUSB",
            "Micro-USB connector",
            Part.makeBox(8.0, 6.2, 3.0, App.Vector(-4.0, -24.2, 1.6)),
            (0.68, 0.70, 0.72),
        ),
        (
            "PyboardMicroSD",
            "microSD socket",
            Part.makeBox(13.5, 15.0, 1.8, App.Vector(-6.75, 3.5, -1.8)),
            (0.55, 0.57, 0.60),
        ),
        (
            "PyboardMCU",
            "STM32F405RG",
            Part.makeBox(10.0, 10.0, 1.2, App.Vector(-5.0, -7.0, 1.6)),
            (0.05, 0.05, 0.06),
        ),
        (
            "PyboardIMU",
            "MMA7660 accelerometer",
            Part.makeBox(3.0, 3.0, 0.9, App.Vector(5.5, 7.0, 1.6)),
            (0.05, 0.05, 0.06),
        ),
    ]
    header_bodies = None
    header_pins = None
    for x in (-15.24, 15.24):
        body = Part.makeBox(
            2.5,
            40.0,
            2.3,
            App.Vector(x - 1.25, -20.0, 1.6),
        )
        header_bodies = (
            body if header_bodies is None else header_bodies.fuse(body)
        )
        for index in range(16):
            pin = Part.makeCylinder(
                0.32,
                5.0,
                App.Vector(x, -19.05 + index * 2.54, -1.6),
            )
            header_pins = (
                pin if header_pins is None else header_pins.fuse(pin)
            )
    pyboard_parts.extend(
        [
            (
                "PyboardHeaders",
                "Pyboard 1x16 headers",
                header_bodies,
                (0.06, 0.06, 0.07),
            ),
            (
                "PyboardPins",
                "Pyboard header pins",
                header_pins,
                (0.78, 0.61, 0.12),
            ),
        ]
    )
    for name, label, shape, color in pyboard_parts:
        features.append(
            add_feature(
                document,
                name,
                label,
                place_pyboard(shape),
                color,
            )
        )

    component_specs = (
        ("J1", "DC input", 8, 10, 8, 12, 18, (0.12, 0.14, 0.16)),
        ("F1", "5x20 mm fuse holder", 23, 7, 7, 34, 18, (0.16, 0.17, 0.18)),
        ("Q1", "TO-220 reverse-polarity MOSFET", 10, 4, 15, 58, 18, (0.08, 0.08, 0.09)),
        ("D1", "TVS diode", 14, 5, 5, 78, 18, (0.18, 0.12, 0.08)),
        ("U6", "OKI-78SR DC/DC", 10, 10, 14, 98, 18, (0.08, 0.09, 0.10)),
        ("U1", "ADS1115 VSSOP-10", 3, 3, 1.2, 115, 62, (0.06, 0.06, 0.07)),
        ("J2", "RF-board Micro-Fit 2x6", 10, 19, 11, 145, 22, (0.10, 0.11, 0.12)),
        ("J3", "Front-panel Micro-Fit 2x8", 10, 25, 11, 145, 58, (0.10, 0.11, 0.12)),
        ("J4", "Station-I/O Micro-Fit 1x6", 10, 19, 11, 145, 88, (0.10, 0.11, 0.12)),
        ("C1", "3V3 decoupling", 5, 3, 7, 108, 72, (0.70, 0.48, 0.10)),
        ("C2", "5V bulk capacitor", 5, 5, 8, 118, 32, (0.10, 0.18, 0.32)),
        ("C3", "5V decoupling", 5, 3, 7, 130, 32, (0.70, 0.48, 0.10)),
    )
    for name, label, width, depth, height, x, y, color in component_specs:
        features.append(
            add_feature(
                document,
                name,
                label,
                centered_box(width, depth, height, x, y, 1.6),
                color,
            )
        )

    for name, x, y in (
        ("R13", 96, 78),
        ("R15", 120, 78),
        ("R16", 100, 90),
    ):
        features.append(
            add_feature(
                document,
                name,
                f"{name} axial resistor",
                centered_box(10.2, 2.5, 2.5, x, y, 3.5),
                (0.70, 0.55, 0.28),
            )
        )

    document.recompute()
    native_path = NATIVE / "pyboard-control-carrier-rev-b.FCStd"
    step_path = STEP / "pyboard-control-carrier-rev-b.step"
    document.saveAs(str(native_path))
    Part.export(features, str(step_path))
    App.closeDocument(document.Name)
    print(f"Generated {native_path}")
    print(f"Generated {step_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
