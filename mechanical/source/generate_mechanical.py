#!/usr/bin/env python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Generate the parametric enclosure and printable service parts in FreeCAD."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import FreeCAD as App

freecad_root = os.environ.get("FREECAD_LOCAL_ROOT")
if freecad_root:
    sys.path.insert(0, f"{freecad_root}/usr/lib/freecad-python3/lib")

import Mesh
import Part


ROOT = Path(__file__).resolve().parents[2]
NATIVE = ROOT / "mechanical/native"
STEP = ROOT / "mechanical/step"
STL = ROOT / "mechanical/stl"

W, D, H = 380.0, 280.0, 130.0
WALL = 3.0
RF_X, RF_Y, RF_Z = 20.0, 30.0, 11.0


def feature(document, name: str, label: str, shape, color):
    obj = document.addObject("Part::Feature", name)
    obj.Label = label
    obj.Shape = shape
    obj.addProperty("App::PropertyString", "Material", "Engineering")
    obj.Material = "See mechanical/README.md"
    if obj.ViewObject is not None:
        obj.ViewObject.ShapeColor = color
    return obj


def tube(radius: float, height: float, x: float, y: float, z: float):
    outer = Part.makeCylinder(radius, height, App.Vector(x, y, z))
    inner = Part.makeCylinder(1.65, height, App.Vector(x, y, z))
    return outer.cut(inner)


def base_shape():
    outer = Part.makeBox(W, D, H - WALL)
    cavity = Part.makeBox(
        W - 2 * WALL,
        D - 2 * WALL,
        H,
        App.Vector(WALL, WALL, WALL),
    )
    base = outer.cut(cavity)

    # Front: 2.42" display, encoder, tune/bypass keys and four light pipes.
    front_cutouts = [
        Part.makeBox(72, WALL + 2, 38, App.Vector(35, -1, 58)),
        Part.makeCylinder(4, WALL + 2, App.Vector(135, -1, 77), App.Vector(0, 1, 0)),
        Part.makeCylinder(3.5, WALL + 2, App.Vector(165, -1, 77), App.Vector(0, 1, 0)),
        Part.makeCylinder(3.5, WALL + 2, App.Vector(190, -1, 77), App.Vector(0, 1, 0)),
    ]
    for x in (225, 245, 265, 285):
        front_cutouts.append(
            Part.makeCylinder(2.6, WALL + 2, App.Vector(x, -1, 77), App.Vector(0, 1, 0))
        )

    # Rear: two SO-239 bulkheads, DC input, station I/O and fuse drawer.
    rear_cutouts = [
        Part.makeCylinder(8.2, WALL + 2, App.Vector(65, D - WALL - 1, 68), App.Vector(0, 1, 0)),
        Part.makeCylinder(8.2, WALL + 2, App.Vector(315, D - WALL - 1, 68), App.Vector(0, 1, 0)),
        Part.makeBox(18, WALL + 2, 14, App.Vector(160, D - WALL - 1, 55)),
        Part.makeBox(28, WALL + 2, 16, App.Vector(200, D - WALL - 1, 54)),
        Part.makeBox(31, WALL + 2, 17, App.Vector(245, D - WALL - 1, 54)),
    ]
    for cutout in front_cutouts + rear_cutouts:
        base = base.cut(cutout)

    # Eight serviceable M3 standoffs correspond to the RF PCB.
    for x, y in (
        (8, 8), (85, 8), (170, 8), (255, 8), (332, 8),
        (8, 212), (170, 212), (332, 212),
    ):
        base = base.fuse(tube(4.5, 8.0, RF_X + x, RF_Y + y, WALL))
    return base


def lid_shape():
    plate = Part.makeBox(W, D, WALL, App.Vector(0, 0, H - WALL))
    front_lip = Part.makeBox(W - 6, 2, 12, App.Vector(3, 3, H - 12))
    rear_lip = Part.makeBox(W - 6, 2, 12, App.Vector(3, D - 5, H - 12))
    return plate.fuse(front_lip).fuse(rear_lip)


def shield_shape():
    # Removable 1 mm detector screen; open at the PCB side.
    outer = Part.makeBox(175, 64, 34)
    inner = Part.makeBox(173, 62, 34, App.Vector(1, 1, -1))
    shell = outer.cut(inner)
    return shell


def control_tray_shape():
    tray = Part.makeBox(176, 116, 2)
    for x, y in ((8, 8), (168, 8), (8, 108), (168, 108)):
        tray = tray.fuse(tube(4.0, 8, x, y, 2))
    return tray


def knob_shape():
    body = Part.makeCylinder(12, 18)
    bore = Part.makeCylinder(3.05, 16, App.Vector(0, 0, -1))
    flat = Part.makeBox(8, 3, 20, App.Vector(-4, 2.2, -1))
    return body.cut(bore.fuse(flat))


def bezel_shape():
    outer = Part.makeBox(80, 46, 4)
    aperture = Part.makeBox(68, 34, 6, App.Vector(6, 6, -1))
    bezel = outer.cut(aperture)
    for x, y in ((4, 4), (76, 4), (4, 42), (76, 42)):
        bezel = bezel.cut(Part.makeCylinder(1.65, 6, App.Vector(x, y, -1)))
    return bezel


def cable_clamp_shape():
    block = Part.makeBox(32, 16, 8)
    channel = Part.makeCylinder(4.2, 32, App.Vector(0, 8, 8), App.Vector(1, 0, 0))
    clamp = block.cut(channel)
    for x in (5, 27):
        clamp = clamp.cut(Part.makeCylinder(1.7, 10, App.Vector(x, 3, -1)))
    return clamp


def main() -> int:
    for directory in (NATIVE, STEP, STL):
        directory.mkdir(parents=True, exist_ok=True)

    document = App.newDocument("AntennaCouplerAssembly")
    base = feature(document, "EnclosureBase", "Enclosure base — 3 mm aluminum", base_shape(), (0.72, 0.72, 0.75))
    lid = feature(document, "Lid", "Removable lid — 3 mm aluminum", lid_shape(), (0.82, 0.82, 0.85))

    rf_board = feature(
        document,
        "RFBoardEnvelope",
        "AC-RF-100 PCB envelope",
        Part.makeBox(340, 220, 1.6, App.Vector(RF_X, RF_Y, RF_Z)),
        (0.12, 0.45, 0.20),
    )
    shield = feature(
        document,
        "DetectorShield",
        "Removable RF detector shield — 1 mm tinplate",
        shield_shape(),
        (0.65, 0.68, 0.70),
    )
    shield.Placement.Base = App.Vector(RF_X + 15, RF_Y + 43, RF_Z + 2)

    tray = feature(
        document,
        "ControlTray",
        "Elevated controller tray — 2 mm aluminum",
        control_tray_shape(),
        (0.60, 0.62, 0.65),
    )
    tray.Placement.Base = App.Vector(190, 145, 60)
    control_board = feature(
        document,
        "ControlBoardEnvelope",
        "AC-CTRL-100 PCB envelope",
        Part.makeBox(160, 100, 1.6),
        (0.10, 0.38, 0.18),
    )
    control_board.Placement.Base = App.Vector(198, 153, 70)

    knob = feature(document, "EncoderKnob", "Encoder knob — PETG", knob_shape(), (0.12, 0.12, 0.12))
    knob.Placement.Base = App.Vector(135, 10, 77)
    bezel = feature(document, "DisplayBezel", "Display bezel — PETG", bezel_shape(), (0.08, 0.08, 0.08))
    bezel.Placement.Base = App.Vector(31, 3, 54)
    clamp = feature(document, "CableClamp", "Coax cable clamp — PA-CF/PETG", cable_clamp_shape(), (0.15, 0.15, 0.15))
    clamp.Placement.Base = App.Vector(174, 250, 12)

    document.addObject("App::FeaturePython", "Parameters")
    parameters = document.getObject("Parameters")
    for name, value in (
        ("EnclosureWidth", W),
        ("EnclosureDepth", D),
        ("EnclosureHeight", H),
        ("WallThickness", WALL),
        ("RFBoardWidth", 340.0),
        ("RFBoardDepth", 220.0),
        ("ControlBoardWidth", 160.0),
        ("ControlBoardDepth", 100.0),
    ):
        parameters.addProperty("App::PropertyLength", name, "Dimensions")
        setattr(parameters, name, value)

    document.recompute()
    document.saveAs(str(NATIVE / "antenna-coupler-assembly.FCStd"))

    Part.export([base], str(STEP / "enclosure-base.step"))
    Part.export([lid], str(STEP / "enclosure-lid.step"))
    Part.export([shield], str(STEP / "detector-shield.step"))
    Part.export([tray], str(STEP / "control-tray.step"))
    Part.export([base, lid, shield, tray, rf_board, control_board], str(STEP / "assembly-reference.step"))

    Mesh.export([knob], str(STL / "encoder-knob.stl"))
    Mesh.export([bezel], str(STL / "display-bezel.stl"))
    Mesh.export([clamp], str(STL / "coax-cable-clamp.stl"))
    print("Generated FreeCAD, STEP and STL mechanical artifacts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
