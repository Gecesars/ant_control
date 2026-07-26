#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Compare KiCad schematic XML netlists with the routed PCB pad netlists."""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pcbnew


def normalize_net(name: str) -> str:
    return name.removeprefix("/")


def schematic_data(
    path: Path,
) -> tuple[dict[str, str], dict[tuple[str, str], str]]:
    root = ET.parse(path).getroot()
    footprints: dict[str, str] = {}
    for component in root.findall("./components/comp"):
        reference = component.attrib["ref"]
        footprint = component.findtext("footprint", default="").strip()
        if footprint:
            footprints[reference] = footprint.rsplit(":", 1)[-1]

    pins: dict[tuple[str, str], str] = {}
    for net in root.findall("./nets/net"):
        net_name = normalize_net(net.attrib["name"])
        if net_name.startswith("unconnected-("):
            continue
        for node in net.findall("node"):
            key = (node.attrib["ref"], node.attrib["pin"])
            previous = pins.setdefault(key, net_name)
            if previous != net_name:
                raise ValueError(
                    f"{path}: {key[0]}.{key[1]} is on both "
                    f"{previous} and {net_name}"
                )
    return footprints, pins


def pcb_data(
    path: Path,
) -> tuple[dict[str, str], dict[tuple[str, str], str]]:
    board = pcbnew.LoadBoard(str(path))
    footprints: dict[str, str] = {}
    pins: dict[tuple[str, str], str] = {}
    for footprint in board.GetFootprints():
        reference = footprint.GetReference()
        if reference.startswith("H"):
            continue
        footprints[reference] = footprint.GetFPID().GetLibItemName().wx_str()
        for pad in footprint.Pads():
            net_name = pad.GetNetname()
            if net_name:
                pins[(reference, str(pad.GetNumber()))] = net_name
    return footprints, pins


def compare(xml_path: Path, pcb_path: Path) -> list[str]:
    schematic_footprints, schematic_pins = schematic_data(xml_path)
    pcb_footprints, pcb_pins = pcb_data(pcb_path)
    errors: list[str] = []

    schematic_refs = set(schematic_footprints)
    pcb_refs = set(pcb_footprints)
    if missing := sorted(schematic_refs - pcb_refs):
        errors.append(f"missing on PCB: {', '.join(missing)}")
    if extra := sorted(pcb_refs - schematic_refs):
        errors.append(f"not present in schematic: {', '.join(extra)}")

    for reference in sorted(schematic_refs & pcb_refs):
        expected = schematic_footprints[reference]
        actual = pcb_footprints[reference]
        if actual != expected:
            errors.append(
                f"{reference}: footprint is {actual}, expected {expected}"
            )

    all_pins = set(schematic_pins) | set(pcb_pins)
    for reference, pin in sorted(all_pins):
        if reference not in schematic_refs and reference not in pcb_refs:
            continue
        expected = schematic_pins.get((reference, pin), "")
        actual = pcb_pins.get((reference, pin), "")
        if actual != expected:
            errors.append(
                f"{reference}.{pin}: PCB net {actual or '<none>'}, "
                f"schematic net {expected or '<none>'}"
            )
    errors.extend(physical_checks(pcb_path))
    return errors


def physical_checks(path: Path) -> list[str]:
    board = pcbnew.LoadBoard(str(path))
    errors: list[str] = []
    bounds = board.GetBoardEdgesBoundingBox()
    measured = (
        round(pcbnew.ToMM(bounds.GetWidth()), 2),
        round(pcbnew.ToMM(bounds.GetHeight()), 2),
    )
    is_rf = "coupler-rf" in path.name
    expected = (340.5, 220.5) if is_rf else (160.5, 100.5)
    if measured != expected:
        errors.append(
            f"board edge bounding box is {measured[0]} x {measured[1]} mm; "
            f"expected {expected[0]} x {expected[1]} mm including line width"
        )

    is_pyboard = "pyboard" in path.name
    if is_pyboard:
        controller = board.FindFootprintByReference("A1")
        if controller is None:
            errors.append("A1 Pyboard carrier footprint is missing")
        else:
            expected_footprint = "Pyboard_v1.1_Dual_1x16"
            actual_footprint = controller.GetFPID().GetLibItemName().wx_str()
            if actual_footprint != expected_footprint:
                errors.append(
                    f"A1 footprint is {actual_footprint}; "
                    f"expected {expected_footprint}"
                )
            pads = {
                str(pad.GetNumber()): pad.GetNetname()
                for pad in controller.Pads()
            }
            if len(pads) != 32:
                errors.append(f"A1 has {len(pads)} pads; expected 32")
            expected_nets = {
                "9": "I2C_SCL",
                "10": "I2C_SDA",
                "14": "GND",
                "15": "3V3",
                "16": "5V",
                "17": "5V",
                "18": "3V3",
                "19": "GND",
                "23": "",
                "24": "",
                "25": "SER",
                "26": "OE_N",
                "27": "SRCLK",
                "28": "RCLK",
                "32": "FREQ",
            }
            for pad, expected_net in expected_nets.items():
                actual_net = pads.get(pad)
                if actual_net != expected_net:
                    errors.append(
                        f"A1.{pad}: net {actual_net or '<none>'}; "
                        f"expected {expected_net or '<none>'}"
                    )

    if not is_rf:
        return errors
    if board.FindFootprintByReference("R21") is None:
        errors.append("R21 OE_N fail-safe pull-up is missing")

    high_current = {
        "RADIO",
        "RADIO_SENSED",
        "DIRECT",
        "RADIO_NODE",
        "ANT_NODE",
        "ANTENNA",
        "CAP_BUS",
    }
    high_current.update(f"L{index}_A" for index in range(1, 8))
    high_current.update(f"RF_L{index}_OUT" for index in range(1, 7))
    high_current.update(f"C{index}_A" for index in range(1, 8))
    tracks_by_net: dict[str, list[float]] = {name: [] for name in high_current}
    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA):
            continue
        if item.GetNetname() in tracks_by_net:
            tracks_by_net[item.GetNetname()].append(pcbnew.ToMM(item.GetWidth()))
    for net_name, widths in sorted(tracks_by_net.items()):
        if not widths:
            errors.append(f"{net_name}: no routed copper")
        elif min(widths) < 1.8:
            errors.append(
                f"{net_name}: {min(widths):.3f} mm RF track is below the "
                "1.8 mm local neck-down floor"
            )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schematic_xml", type=Path)
    parser.add_argument("pcb", type=Path)
    args = parser.parse_args()
    errors = compare(args.schematic_xml, args.pcb)
    if errors:
        print(f"{args.pcb}: netlist mismatch", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print(f"{args.pcb}: schematic and PCB nets match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
