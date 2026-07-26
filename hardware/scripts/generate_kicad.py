#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Generate native KiCad schematics and the Rev-A/Rev-B two-layer PCBs.

The generated files remain editable in KiCad. Rerunning this script replaces
them, so intentional GUI edits must be incorporated here before regeneration.
"""

from __future__ import annotations

import copy
import argparse
import json
import math
import os
import re
import sys
import uuid
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Iterable

import pcbnew
from kiutils.items.common import (
    Effects,
    Font,
    Justify,
    PageSettings,
    Position,
    Property,
    TitleBlock,
)
from kiutils.items.schitems import (
    Connection,
    LocalLabel,
    NoConnect,
    SchematicSymbol,
    SymbolProjectInstance,
    SymbolProjectPath,
    Text,
)
from kiutils.schematic import Schematic
from kiutils.symbol import Symbol, SymbolLib


ROOT = Path(__file__).resolve().parents[2]
KICAD_ROOT = Path(
    os.environ.get(
        "KICAD_LOCAL_ROOT",
        "/mnt/eftx-data/cache/antenna-coupler-tools/kicad/root",
    )
)
SYMBOL_DIR = KICAD_ROOT / "usr/share/kicad/symbols"
FOOTPRINT_DIR = KICAD_ROOT / "usr/share/kicad/footprints"
CUSTOM_SYMBOL_DIR = ROOT / "hardware/libraries"


def uid() -> str:
    return str(uuid.uuid4())


@dataclass
class SymbolSpec:
    library: str
    entry: str
    reference: str
    value: str
    footprint: str
    x: float
    y: float
    nets: dict[str, str | None]
    datasheet: str = ""
    in_bom: bool = True
    on_board: bool = True
    property_offsets: dict[
        str, tuple[float, float, float, bool]
    ] = field(default_factory=dict)
    label_length: float = 5.08
    label_size: float = 0.9


class SchematicBuilder:
    def __init__(
        self,
        project: str,
        title: str,
        paper: str = "A2",
        revision: str = "Rev A",
    ) -> None:
        self.project = project
        self.sch = Schematic.create_new()
        self.sch.version = "20231120"
        self.sch.generator = "eeschema"
        self.sch.uuid = uid()
        self.sch.paper = PageSettings(paperSize=paper)
        self.sch.titleBlock = TitleBlock(
            title=title,
            date="2026-07-26",
            revision=revision,
            company="Open hardware / antenna-coupler",
            comments={
                1: "PROTOTYPE — validate with VNA and staged RF power",
                2: "Hardware CERN-OHL-S-2.0",
            },
        )
        self._libraries: dict[str, SymbolLib] = {}
        self._embedded: set[str] = set()
        self._wire_segments: list[
            tuple[str, tuple[float, float], tuple[float, float], str]
        ] = []
        self.specs: list[SymbolSpec] = []

    def _library(self, name: str) -> SymbolLib:
        if name not in self._libraries:
            custom_path = CUSTOM_SYMBOL_DIR / f"{name}.kicad_sym"
            library_path = (
                custom_path
                if custom_path.exists()
                else SYMBOL_DIR / f"{name}.kicad_sym"
            )
            self._libraries[name] = SymbolLib.from_file(
                str(library_path)
            )
        return self._libraries[name]

    def _raw_symbol(self, library: str, entry: str) -> Symbol:
        return next(
            symbol
            for symbol in self._library(library).symbols
            if symbol.entryName == entry
        )

    def _embed(self, library: str, entry: str) -> None:
        lib_id = f"{library}:{entry}"
        if lib_id in self._embedded:
            return
        source = self._raw_symbol(library, entry)
        if source.extends:
            # Schematics embed a resolved symbol. Library inheritance is useful
            # inside .kicad_sym files, but leaving an `extends` reference inside
            # lib_symbols makes the standalone schematic dependent on a library.
            base = self._pin_source(library, entry)
            symbol = copy.deepcopy(base)
            symbol.properties = copy.deepcopy(source.properties)
        else:
            symbol = copy.deepcopy(source)
        symbol.libId = lib_id
        symbol.extends = None
        if library == "Connector_Generic":
            # External net labels carry the actual interface names. Hiding the
            # generic "Pin_1" names keeps dense carrier/header symbols legible.
            symbol.pinNamesHide = True
        self.sch.libSymbols.append(symbol)
        self._embedded.add(lib_id)

    def _pin_source(self, library: str, entry: str) -> Symbol:
        symbol = self._raw_symbol(library, entry)
        if symbol.extends:
            return self._pin_source(library, symbol.extends)
        return symbol

    @staticmethod
    def _pins(symbol: Symbol) -> list:
        pins = list(symbol.pins)
        for unit in symbol.units:
            if unit.unitId in (None, 0, 1):
                pins.extend(unit.pins)
        return pins

    @staticmethod
    def _between(value: float, end_a: float, end_b: float) -> bool:
        tolerance = 1e-6
        return min(end_a, end_b) - tolerance <= value <= max(
            end_a, end_b
        ) + tolerance

    @classmethod
    def _segments_intersect(
        cls,
        start_a: tuple[float, float],
        end_a: tuple[float, float],
        start_b: tuple[float, float],
        end_b: tuple[float, float],
    ) -> bool:
        """Return true for touching/overlapping orthogonal schematic wires."""
        tolerance = 1e-6
        a_vertical = abs(start_a[0] - end_a[0]) < tolerance
        b_vertical = abs(start_b[0] - end_b[0]) < tolerance
        if a_vertical and b_vertical:
            return (
                abs(start_a[0] - start_b[0]) < tolerance
                and cls._between(start_a[1], start_b[1], end_b[1])
                or abs(start_a[0] - start_b[0]) < tolerance
                and cls._between(end_a[1], start_b[1], end_b[1])
                or abs(start_a[0] - start_b[0]) < tolerance
                and cls._between(start_b[1], start_a[1], end_a[1])
            )
        if not a_vertical and not b_vertical:
            return (
                abs(start_a[1] - start_b[1]) < tolerance
                and cls._between(start_a[0], start_b[0], end_b[0])
                or abs(start_a[1] - start_b[1]) < tolerance
                and cls._between(end_a[0], start_b[0], end_b[0])
                or abs(start_a[1] - start_b[1]) < tolerance
                and cls._between(start_b[0], start_a[0], end_a[0])
            )
        if a_vertical:
            vertical_start, vertical_end = start_a, end_a
            horizontal_start, horizontal_end = start_b, end_b
        else:
            vertical_start, vertical_end = start_b, end_b
            horizontal_start, horizontal_end = start_a, end_a
        return cls._between(
            vertical_start[0], horizontal_start[0], horizontal_end[0]
        ) and cls._between(
            horizontal_start[1], vertical_start[1], vertical_end[1]
        )

    def _guard_wire(
        self,
        net: str,
        start: Position,
        end: Position,
        owner: str,
    ) -> None:
        start_xy = (start.X, start.Y)
        end_xy = (end.X, end.Y)
        for other_net, other_start, other_end, other_owner in self._wire_segments:
            if other_net == net:
                continue
            if self._segments_intersect(start_xy, end_xy, other_start, other_end):
                raise ValueError(
                    "schematic wire collision: "
                    f"{owner} ({net}) intersects {other_owner} ({other_net})"
                )
        self._wire_segments.append((net, start_xy, end_xy, owner))

    def add(self, spec: SymbolSpec) -> None:
        grid = 1.27
        spec = replace(
            spec,
            x=round(spec.x / grid) * grid,
            y=round(spec.y / grid) * grid,
        )
        self.specs.append(spec)
        self._embed(spec.library, spec.entry)
        library_symbol = self._raw_symbol(spec.library, spec.entry)
        source = self._pin_source(spec.library, spec.entry)
        pins = self._pins(source)
        pin_sheet_y = [spec.y - pin.position.Y for pin in pins] or [spec.y]
        symbol_top = min(pin_sheet_y)
        symbol_bottom = max(pin_sheet_y)
        horizontal_device = (
            spec.library == "Device"
            and len(
                {
                    round(float(pin.position.Y), 3)
                    for pin in pins
                }
            )
            == 1
        )
        if spec.library == "Device" and not horizontal_device:
            default_properties = {
                "Reference": (-6.0, -1.5, 0.0, False),
                "Value": (6.0, 1.5, 0.0, False),
            }
        else:
            default_properties = {
                "Reference": (
                    0.0,
                    symbol_top - spec.y - 3.0,
                    0.0,
                    False,
                ),
                "Value": (
                    0.0,
                    symbol_bottom - spec.y + 3.0,
                    0.0,
                    False,
                ),
            }
        properties = copy.deepcopy(library_symbol.properties)
        if not properties and library_symbol.extends:
            properties = copy.deepcopy(
                self._raw_symbol(spec.library, library_symbol.extends).properties
            )

        wanted = {
            "Reference": spec.reference,
            "Value": spec.value,
            "Footprint": spec.footprint,
            "Datasheet": spec.datasheet,
        }
        found: set[str] = set()
        for prop in properties:
            if prop.key in wanted:
                prop.value = wanted[prop.key]
                found.add(prop.key)
            prop.position.X += spec.x
            prop.position.Y += spec.y
            if prop.effects is None:
                prop.effects = Effects(font=Font(width=1.27, height=1.27))
            if prop.key not in {"Reference", "Value"}:
                prop.effects.hide = True
            placement = spec.property_offsets.get(
                prop.key,
                default_properties.get(prop.key),
            )
            if placement is not None:
                offset_x, offset_y, angle, hide = placement
                prop.position = Position(
                    spec.x + offset_x,
                    spec.y + offset_y,
                    angle,
                )
                prop.effects.hide = hide
                if prop.key in {"Reference", "Value"}:
                    prop.effects.font = Font(width=1.0, height=1.0)
        for key, value in wanted.items():
            if key not in found:
                offset_x, offset_y, angle, hide = spec.property_offsets.get(
                    key,
                    default_properties.get(
                        key,
                        (
                            0.0,
                            0.0,
                            0.0,
                            key in {"Footprint", "Datasheet"},
                        ),
                    ),
                )
                properties.append(
                    Property(
                        key=key,
                        value=value,
                        position=Position(
                            spec.x + offset_x,
                            spec.y + offset_y,
                            angle,
                        ),
                        effects=Effects(
                            font=Font(width=1.27, height=1.27),
                            hide=hide,
                        ),
                    )
                )

        instance = SchematicSymbol(
            libraryNickname=spec.library,
            entryName=spec.entry,
            position=Position(spec.x, spec.y, 0),
            unit=1,
            inBom=spec.in_bom,
            onBoard=spec.on_board,
            dnp=None,
            uuid=uid(),
            properties=properties,
            pins={pin.number: uid() for pin in pins},
            instances=[
                SymbolProjectInstance(
                    name=self.project,
                    paths=[
                        SymbolProjectPath(
                            sheetInstancePath=f"/{self.sch.uuid}",
                            reference=spec.reference,
                            unit=1,
                        )
                    ],
                )
            ],
        )
        self.sch.schematicSymbols.append(instance)

        known_pins = {pin.number for pin in pins}
        unknown = set(spec.nets) - known_pins
        if unknown:
            raise ValueError(
                f"{spec.reference} {spec.library}:{spec.entry}: unknown pins {unknown}; "
                f"valid={sorted(known_pins)}"
            )
        for pin in pins:
            # KiCad symbol-library Y coordinates use the mathematical axis,
            # while schematic sheet coordinates increase downward.
            position = Position(spec.x + pin.position.X, spec.y - pin.position.Y, 0)
            net = spec.nets.get(pin.number)
            if net:
                outward = {
                    0: (-spec.label_length, 0.0),
                    90: (0.0, spec.label_length),
                    180: (spec.label_length, 0.0),
                    270: (0.0, -spec.label_length),
                }.get(
                    int(pin.position.angle or 0) % 360,
                    (-spec.label_length, 0.0),
                )
                label_angle = {
                    (-1, 0): 0,
                    (1, 0): 180,
                    (0, 1): 90,
                    (0, -1): 270,
                }[
                    (
                        int(math.copysign(1, outward[0]))
                        if outward[0]
                        else 0,
                        int(math.copysign(1, outward[1]))
                        if outward[1]
                        else 0,
                    )
                ]
                label_position = Position(
                    position.X + outward[0],
                    position.Y + outward[1],
                    label_angle,
                )
                self._guard_wire(
                    net, position, label_position, f"{spec.reference}.{pin.number}"
                )
                self.sch.graphicalItems.append(
                    Connection(
                        type="wire",
                        points=[position, label_position],
                        uuid=uid(),
                    )
                )
                self.sch.labels.append(
                    LocalLabel(
                        text=net,
                        position=label_position,
                        effects=Effects(
                            font=Font(
                                width=spec.label_size,
                                height=spec.label_size,
                            )
                        ),
                        uuid=uid(),
                    )
                )
            else:
                self.sch.noConnects.append(NoConnect(position=position, uuid=uid()))

    def note(self, text: str, x: float, y: float, size: float = 1.27) -> None:
        self.sch.texts.append(
            Text(
                text=text,
                position=Position(x, y, 0),
                effects=Effects(
                    font=Font(width=size, height=size),
                    justify=Justify(horizontally="left"),
                ),
                uuid=uid(),
            )
        )

    def write(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.sch.to_file(str(path), encoding="utf-8")


def conn(entry: str, ref: str, value: str, footprint: str, x: float, y: float,
         nets: list[str | None]) -> SymbolSpec:
    return SymbolSpec(
        "Connector_Generic",
        entry,
        ref,
        value,
        footprint,
        x,
        y,
        {str(index): net for index, net in enumerate(nets, start=1)},
    )


def g5le(ref: str, value: str, x: float, y: float, common: str, nc: str | None,
         no: str | None, coil: str) -> SymbolSpec:
    return SymbolSpec(
        "Relay",
        "G5LE-1",
        ref,
        value,
        "Relay_THT:Relay_SPDT_Omron-G5LE-1",
        x,
        y,
        {"1": common, "4": nc, "3": no, "2": coil, "5": "VREL"},
        "https://components.omron.com/eu-en/products/relays/G5LE",
    )


def passive(entry: str, ref: str, value: str, footprint: str, x: float, y: float,
            net1: str, net2: str) -> SymbolSpec:
    return SymbolSpec(
        "Device", entry, ref, value, footprint, x, y, {"1": net1, "2": net2}
    )


def build_rf_schematic(path: Path) -> SchematicBuilder:
    b = SchematicBuilder(
        "antenna-coupler-rf",
        "AC-RF-100 — RF network, tandem-match detector and relay drivers",
        "A2",
    )
    b.note("FAIL-SAFE BYPASS AND TANDEM-MATCH (bridge is always inline)", 20, 15, 1.8)

    b.add(
        conn(
            "Conn_01x02",
            "J1",
            "RADIO COAX PIGTAIL",
            "AC_RF:Coax_Pigtail_5mm",
            25,
            35,
            ["RADIO", "GND"],
        )
    )
    b.add(
        SymbolSpec(
            "Device",
            "Transformer_1P_1S",
            "T1",
            "CURRENT 1:20 FT82-43",
            "AC_RF:Toroid_FT82_Horizontal",
            55,
            35,
            {"1": "RADIO", "2": "RADIO_SENSED", "3": "FWD_RAW", "4": "GND"},
        )
    )
    b.add(
        SymbolSpec(
            "Device",
            "Transformer_1P_1S",
            "T2",
            "VOLTAGE 20:1 FT82-43",
            "AC_RF:Toroid_FT82_Horizontal",
            85,
            35,
            {"1": "RADIO_SENSED", "2": "GND", "3": "FWD_RAW", "4": "REV_RAW"},
        )
    )
    b.add(
        SymbolSpec(
            "Relay",
            "G2RL-2",
            "K0",
            "NETWORK / NC BYPASS",
            "Relay_THT:Relay_DPDT_Omron_G2RL-2",
            125,
            35,
            {
                "A1": "DRV15",
                "A2": "VREL",
                "11": "RADIO_SENSED",
                "12": "DIRECT",
                "14": "RADIO_NODE",
                "21": "ANTENNA",
                "22": "DIRECT",
                "24": "ANT_NODE",
            },
            "https://components.omron.com/eu-en/sites/components.omron.com.eu/files/datasheet_pdf/J117-E1.pdf",
        )
    )
    b.add(
        conn(
            "Conn_01x02",
            "J2",
            "ANTENNA COAX PIGTAIL",
            "AC_RF:Coax_Pigtail_5mm",
            165,
            35,
            ["ANTENNA", "GND"],
        )
    )

    b.note("SERIES INDUCTOR BANK — NC contact bypasses each inductor", 20, 62, 1.6)
    l_values = ("0.10uH", "0.22uH", "0.47uH", "1.0uH", "2.2uH", "4.7uH", "10uH")
    l_footprints = (
        "AC_RF:L_Aircore_32mm",
        "AC_RF:L_Aircore_32mm",
        "AC_RF:L_Aircore_38mm",
        "AC_RF:L_Toroid_T130",
        "AC_RF:L_Toroid_T130",
        "AC_RF:L_Toroid_T130",
        "AC_RF:L_Toroid_T130",
    )
    previous = "RADIO_NODE"
    for index, (value, footprint) in enumerate(zip(l_values, l_footprints), start=1):
        next_net = "ANT_NODE" if index == 7 else f"RF_L{index}_OUT"
        coil_node = f"L{index}_A"
        x = 30 + (index - 1) * 52
        b.add(g5le(f"K{index}", f"L{index} SELECT", x, 85, previous, next_net,
                   coil_node, f"DRV{index - 1}"))
        b.add(passive("L", f"L{index}", value, footprint, x + 20, 85,
                      coil_node, next_net))
        previous = next_net

    b.note("SHUNT CAPACITOR BANK — K15 selects RADIO or ANTENNA side", 20, 120, 1.6)
    b.add(g5le("K15", "CAP SIDE", 30, 140, "CAP_BUS", "RADIO_NODE",
               "ANT_NODE", "DRV7"))
    c_values = ("47pF", "100pF", "220pF", "470pF", "1nF", "2.2nF", "4.7nF")
    c_footprints = (
        "Capacitor_THT:C_Disc_D12.5mm_W5.0mm_P10.00mm",
        "Capacitor_THT:C_Disc_D12.5mm_W5.0mm_P10.00mm",
        "Capacitor_THT:C_Disc_D12.5mm_W5.0mm_P10.00mm",
        "AC_RF:C_HV_P15_D20",
        "AC_RF:C_HV_P15_D20",
        "AC_RF:C_HV_P15_D20",
        "AC_RF:C_HV_P15_D20",
    )
    for offset, (value, footprint) in enumerate(zip(c_values, c_footprints)):
        index = 8 + offset
        x = 80 + offset * 45
        capacitor_top = f"C{offset + 1}_A"
        b.add(g5le(f"K{index}", f"C{offset + 1} SELECT", x, 140, "CAP_BUS",
                   None, capacitor_top, f"DRV{8 + offset}"))
        b.add(passive("C", f"C{offset + 1}", value, footprint, x + 18, 140,
                      capacitor_top, "GND"))

    b.note("20 dB PADS AND LOG DETECTORS", 20, 178, 1.6)
    detector_fp = "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"
    for channel, raw, output, x in (
        ("FWD", "FWD_RAW", "FWD_V", 55),
        ("REV", "REV_RAW", "REV_V", 160),
    ):
        rbase = 1 if channel == "FWD" else 4
        mid = f"{channel}_PAD_MID"
        detector_in = f"{channel}_DET_H"
        b.add(passive("R", f"R{rbase}", "40.2R 1W",
                      "Resistor_THT:R_Axial_DIN0614_L14.3mm_D5.7mm_P20.32mm_Horizontal",
                      x, 195, raw, mid))
        b.add(passive("R", f"R{rbase + 1}", "40.2R 1W",
                      "Resistor_THT:R_Axial_DIN0614_L14.3mm_D5.7mm_P20.32mm_Horizontal",
                      x + 20, 195, mid, detector_in))
        b.add(passive("R", f"R{3 if channel == 'FWD' else 6}", "10.0R 1W",
                      "Resistor_THT:R_Axial_DIN0614_L14.3mm_D5.7mm_P20.32mm_Horizontal",
                      x + 10, 210, mid, "GND"))
        b.add(passive("R", f"R{7 if channel == 'FWD' else 8}", "52.3R 1%",
                      "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                      x + 30, 210, detector_in, "GND"))
        b.add(
            conn(
                "Conn_01x08",
                f"U{1 if channel == 'FWD' else 2}",
                "AD8307ARZ",
                detector_fp,
                x + 55,
                200,
                [
                    f"{channel}_INM",
                    "GND",
                    f"{channel}_OFS",
                    output,
                    None,
                    "5V_RF",
                    "5V_RF",
                    f"{channel}_INP",
                ],
            )
        )
        b.add(passive("C", f"C{20 if channel == 'FWD' else 22}", "1nF C0G",
                      "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm",
                      x + 42, 190, detector_in, f"{channel}_INP"))
        b.add(passive("C", f"C{21 if channel == 'FWD' else 23}", "1nF C0G",
                      "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm",
                      x + 42, 220, "GND", f"{channel}_INM"))
        b.add(passive("C", f"C{24 if channel == 'FWD' else 25}", "100nF",
                      "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm",
                      x + 58, 220, f"{channel}_OFS", "GND"))

    b.add(
        SymbolSpec(
            "Comparator",
            "LMV7219M5",
            "U3",
            "LMV7219",
            "Package_TO_SOT_SMD:SOT-23-5",
            265,
            200,
            {"1": "FREQ", "2": "GND", "3": "FREQ_SAMPLE", "4": "FREQ_BIAS", "5": "3V3"},
            "https://www.ti.com/lit/ds/symlink/lmv7219.pdf",
        )
    )
    b.add(passive("C", "C26", "100pF C0G",
                  "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm",
                  240, 220, "FWD_RAW", "FREQ_SAMPLE"))
    b.add(passive("R", "R17", "100K",
                  "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                  255, 220, "FREQ_SAMPLE", "FREQ_BIAS"))
    b.add(passive("R", "R18", "10K",
                  "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                  275, 220, "3V3", "FREQ_BIAS"))
    b.add(passive("R", "R19", "10K",
                  "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                  295, 220, "FREQ_BIAS", "GND"))
    b.add(passive("R", "R20", "10K",
                  "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                  315, 220, "3V3", "RF_TEMP"))
    b.add(passive("R", "TH1", "NTC 10K",
                  "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm",
                  335, 220, "RF_TEMP", "GND"))
    for index, (net, x) in enumerate((("3V3", 350), ("GND", 370)), start=1):
        b.add(
            SymbolSpec(
                "power",
                "PWR_FLAG",
                f"#FLG10{index:02d}",
                "PWR_FLAG",
                "",
                x,
                220,
                {"1": net},
                in_bom=False,
                on_board=False,
            )
        )

    b.note("LOCAL SUPPLY DECOUPLING", 300, 178, 1.4)
    for reference, value, supply, x, y in (
        ("C27", "100nF X7R", "5V_RF", 300, 185),
        ("C28", "100nF X7R", "5V_RF", 320, 185),
        ("C29", "10uF 16V", "5V_RF", 340, 185),
        ("C30", "10uF 16V", "5V_RF", 360, 185),
        ("C31", "100nF X7R", "3V3", 300, 207),
        ("C32", "100nF X7R", "3V3", 320, 207),
        ("C33", "100nF X7R", "3V3", 340, 207),
    ):
        footprint = (
            "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm"
            if value.startswith("10uF")
            else "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm"
        )
        entry = "C_Polarized" if value.startswith("10uF") else "C"
        b.add(passive(entry, reference, value, footprint, x, y, supply, "GND"))

    b.note("STATIC SHIFT REGISTERS AND RELAY DRIVERS", 20, 240, 1.6)
    b.add(passive(
        "R",
        "R21",
        "10K OE FAIL-SAFE",
        "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
        365,
        207,
        "3V3",
        "OE_N",
    ))
    shift_pin_outputs = ("15", "1", "2", "3", "4", "5", "6", "7")
    for chip, base_bit, x in ((4, 0, 85), (5, 8, 185)):
        nets = {
            "14": "SER" if chip == 4 else "SHIFT_CHAIN",
            "11": "SRCLK",
            "12": "RCLK",
            "13": "OE_N",
            "10": "3V3",
            "8": "GND",
            "16": "3V3",
            "9": "SHIFT_CHAIN" if chip == 4 else None,
        }
        nets.update(
            {pin: f"SR{base_bit + i}" for i, pin in enumerate(shift_pin_outputs)}
        )
        b.add(
            SymbolSpec(
                "74xx",
                "74HC595",
                f"U{chip}",
                "SN74HC595N",
                "Package_DIP:DIP-16_W7.62mm",
                x,
                265,
                nets,
                "https://www.ti.com/lit/ds/symlink/sn74hc595.pdf",
            )
        )
    for chip, base_bit, x in ((6, 0, 285), (7, 8, 365)):
        nets = {"9": "GND", "10": "VREL"}
        for i in range(8):
            nets[str(1 + i)] = f"SR{base_bit + i}"
            nets[str(18 - i)] = f"DRV{base_bit + i}"
        b.add(
            SymbolSpec(
                "Transistor_Array",
                "ULN2803A",
                f"U{chip}",
                "ULN2803A",
                "Package_DIP:DIP-18_W7.62mm",
                x,
                265,
                nets,
                "https://www.st.com/resource/en/datasheet/uln2803a.pdf",
            )
        )
    b.add(
        conn(
            "Conn_02x06_Odd_Even",
            "J3",
            "CONTROL",
            "Connector_Molex:Molex_Micro-Fit_3.0_43045-1200_2x06_P3.00mm_Horizontal",
            35,
            270,
            [
                "VREL", "GND", "3V3", "5V_RF", "SER", "SRCLK",
                "RCLK", "OE_N", "FWD_V", "REV_V", "FREQ", "RF_TEMP",
            ],
        )
    )
    b.write(path)
    return b


def build_control_schematic(
    path: Path,
    controller: str = "pico",
) -> SchematicBuilder:
    if controller not in {"pico", "pyboard"}:
        raise ValueError(f"unsupported controller {controller}")
    is_pyboard = controller == "pyboard"
    project_name = (
        "antenna-coupler-control-pyboard"
        if is_pyboard
        else "antenna-coupler-control"
    )
    controller_name = (
        "STM32F405RG / Pyboard v1.1"
        if is_pyboard
        else "RP2040 controller"
    )
    b = SchematicBuilder(
        project_name,
        (
            f"AC-CTRL-F405 — protected power, {controller_name}, ADC and interfaces"
            if is_pyboard
            else f"AC-CTRL-100 — protected power, {controller_name}, ADC and interfaces"
        ),
        "A3",
        revision="Rev B" if is_pyboard else "Rev A",
    )
    power_y = 38 if is_pyboard else 35
    power_x = (
        {
            "J1": 30,
            "F1": 78,
            "Q1": 125,
            "D1": 172,
            "U6": 225,
        }
        if is_pyboard
        else {
            "J1": 25,
            "F1": 55,
            "Q1": 85,
            "D1": 115,
            "U6": 150,
        }
    )
    b.note("11–15 V INPUT, PROTECTION AND 5 V CONVERSION", 18, 15, 1.7)
    b.add(conn("Conn_01x02", "J1", "11-15V DC IN",
               "Connector_Molex:Molex_Micro-Fit_3.0_43650-0200_1x02_P3.00mm_Horizontal",
               power_x["J1"], power_y, ["VIN_RAW", "GND"]))
    b.add(passive("Fuse", "F1", "2A T", "Fuse:Fuseholder_Clip-5x20mm_Bel_FC-203-22_Lateral_P17.80x5.00mm_D1.17mm_Horizontal",
                  power_x["F1"], power_y, "VIN_RAW", "VIN_FUSED"))
    b.add(
        SymbolSpec(
            "Transistor_FET",
            "IRF4905",
            "Q1",
            "IRF4905",
            "Package_TO_SOT_THT:TO-220-3_Vertical",
            power_x["Q1"],
            power_y,
            {"1": "GND", "2": "VREL", "3": "VIN_FUSED"},
            "https://www.infineon.com/dgdl/irf4905pbf.pdf",
            property_offsets=(
                {
                    "Reference": (-8.0, -8.0, 0.0, False),
                    "Value": (8.0, 8.0, 0.0, False),
                }
                if is_pyboard
                else {}
            ),
        )
    )
    b.add(passive("D_TVS", "D1", "1.5KE18A", "Diode_THT:D_DO-201AD_P15.24mm_Horizontal",
                  power_x["D1"], power_y, "VREL", "GND"))
    b.add(
        conn(
            "Conn_01x03",
            "U6",
            "OKI-78SR-5/1.5",
            "Converter_DCDC:Converter_DCDC_Murata_OKI-78SR_Vertical",
            power_x["U6"],
            power_y,
            ["VREL", "GND", "5V"],
        )
    )

    if is_pyboard:
        b.note("STM32F405RG / PYBOARD V1.1 CONTROLLER", 18, 70, 1.7)
        pyboard_nets: dict[str, str | None] = {
            "1": "ENC_A",       # Y1 / PC6
            "2": "ENC_B",       # Y2 / PC7
            "3": "ENC_SW",      # Y3 / PB8
            "4": "TUNE_SW",     # Y4 / PB9
            "5": "BYPASS_SW",   # Y5 / PB12
            "6": "PTT_IN",      # Y6 / PB13
            "7": "PTT_OUT",     # Y7 / PB14
            "8": "INHIBIT",     # Y8 / PB15
            "9": "I2C_SCL",     # Y9 / PB10 / I2C2_SCL
            "10": "I2C_SDA",    # Y10 / PB11 / I2C2_SDA
            "11": "POWER_LED",  # Y11 / PB0
            "12": "RF_LED",     # Y12 / PB1
            "13": None,         # RST
            "14": "GND",
            "15": "3V3",
            "16": "5V",         # V+
            "17": "5V",         # V+
            "18": "3V3",
            "19": "GND",
            "20": None,         # RST
            "21": "TUNE_LED",   # X12 / PC5
            "22": "FAULT_LED",  # X11 / PC4
            "23": None,         # X10 / PB7 / I2C1_SDA reserved MMA7660
            "24": None,         # X9 / PB6 / I2C1_SCL reserved MMA7660
            "25": "SER",        # X8 / PA7 / SPI1_MOSI
            "26": "OE_N",       # X7 / PA6
            "27": "SRCLK",      # X6 / PA5 / SPI1_SCK
            "28": "RCLK",       # X5 / PA4
            "29": None,         # X4 / PA3
            "30": None,         # X3 / PA2
            "31": None,         # X2 / PA1
            "32": "FREQ",       # X1 / PA0 / TIM2_CH1
        }
        b.add(
            SymbolSpec(
                "Connector_Generic",
                "Conn_02x16_Odd_Even",
                "A1",
                "MicroPython Pyboard v1.1",
                "AC_RF:Pyboard_v1.1_Dual_1x16",
                78,
                135,
                pyboard_nets,
                "https://micropython.org/resources/PYBv11-schematics.pdf",
                property_offsets={
                    "Reference": (0.0, -26.0, 0.0, False),
                    "Value": (0.0, 26.0, 0.0, False),
                },
                label_length=7.62,
                label_size=0.85,
            )
        )
        b.note(
            "MMA7660 uses internal I2C1. Panel/ADS1115 use separate I2C2 on Y9/Y10.",
            18,
            180,
            1.1,
        )
    else:
        b.note("RP2040 CONTROLLER", 18, 70, 1.7)
        pico_nets: dict[str, str | None] = {
            "4": "SER",
            "5": "SRCLK",
            "6": "RCLK",
            "7": "OE_N",
            "9": "FREQ",
            "11": "I2C_SDA",
            "12": "I2C_SCL",
            "14": "ENC_A",
            "15": "ENC_B",
            "16": "ENC_SW",
            "17": "TUNE_SW",
            "19": "BYPASS_SW",
            "20": "PTT_IN",
            "21": "PTT_OUT",
            "22": "INHIBIT",
            "24": "FAULT_LED",
            "25": "TUNE_LED",
            "26": "POWER_LED",
            "27": "RF_LED",
            "30": None,
            "36": "3V3",
            "37": None,
            "39": "5V",
            "40": None,
        }
        for pin in ("3", "8", "13", "18", "23", "28", "38"):
            pico_nets[pin] = "GND"
        pico_nets["33"] = "AGND"
        b.add(
            SymbolSpec(
                "AC_MCU",
                "RaspberryPi_Pico",
                "A1",
                "Raspberry Pi Pico H",
                "Module:RaspberryPi_Pico_Common_THT",
                90,
                115,
                pico_nets,
                "https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf",
            )
        )
    b.add(passive("R", "R13", "100K 1%",
                  "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                  165 if is_pyboard else 160,
                  200 if is_pyboard else 135,
                  "VREL", "VIN_ADC"))
    b.add(passive("R", "R15", "22K 1%",
                  "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                  210 if is_pyboard else 185,
                  200 if is_pyboard else 135,
                  "VIN_ADC", "GND"))
    b.add(passive("R", "R16", "0R",
                  "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                  255 if is_pyboard else 205,
                  200 if is_pyboard else 135,
                  "GND" if is_pyboard else "AGND", "GND"))
    b.add(
        SymbolSpec(
            "power",
            "PWR_FLAG",
            "#FLG2001",
            "PWR_FLAG",
            "",
            275 if is_pyboard else 175,
            power_y,
            {"1": "5V"},
            in_bom=False,
            on_board=False,
            property_offsets={
                "Reference": (0.0, 0.0, 0.0, True),
                "Value": (0.0, 0.0, 0.0, True),
            },
        )
    )
    if is_pyboard:
        for flag_number, flag_net, flag_x in (
            (2002, "3V3", 295),
            (2003, "GND", 315),
        ):
            b.add(
                SymbolSpec(
                    "power",
                    "PWR_FLAG",
                    f"#FLG{flag_number}",
                    "PWR_FLAG",
                    "",
                    flag_x,
                    35,
                    {"1": flag_net},
                    in_bom=False,
                    on_board=False,
                    property_offsets={
                        "Reference": (0.0, 0.0, 0.0, True),
                        "Value": (0.0, 0.0, 0.0, True),
                    },
                )
            )

    b.add(
        SymbolSpec(
            "Analog_ADC",
            "ADS1115IDGS",
            "U1",
            "ADS1115IDGST",
            "Package_SO:VSSOP-10_3x3mm_P0.5mm",
            190 if is_pyboard else 175,
            125 if is_pyboard else 105,
            {
                "1": "GND",
                "2": None,
                "3": "GND",
                "4": "FWD_V",
                "5": "REV_V",
                "6": "VIN_ADC",
                "7": "RF_TEMP",
                "8": "3V3",
                "9": "I2C_SDA",
                "10": "I2C_SCL",
            },
            "https://www.ti.com/lit/ds/symlink/ads1115.pdf",
            property_offsets=(
                {
                    "Reference": (-15.0, -17.0, 0.0, False),
                    "Value": (15.0, 17.0, 0.0, False),
                }
                if is_pyboard
                else {}
            ),
            label_length=7.62 if is_pyboard else 5.08,
            label_size=0.85 if is_pyboard else 0.9,
        )
    )
    b.add(
        conn(
            "Conn_02x06_Odd_Even",
            "J2",
            "RF BOARD",
            "Connector_Molex:Molex_Micro-Fit_3.0_43045-1200_2x06_P3.00mm_Horizontal",
            310 if is_pyboard else 235,
            105 if is_pyboard else 100,
            [
                "VREL", "GND", "3V3", "5V", "SER", "SRCLK",
                "RCLK", "OE_N", "FWD_V", "REV_V", "FREQ", "RF_TEMP",
            ],
        )
    )
    b.add(
        conn(
            "Conn_02x08_Odd_Even",
            "J3",
            "FRONT PANEL",
            "Connector_Molex:Molex_Micro-Fit_3.0_43045-1600_2x08_P3.00mm_Horizontal",
            310 if is_pyboard else 235,
            170 if is_pyboard else 150,
            [
                "5V", "GND", "I2C_SDA", "I2C_SCL", "ENC_A", "ENC_B",
                "ENC_SW", "TUNE_SW", "BYPASS_SW", "FAULT_LED", "TUNE_LED",
                "RF_LED", "POWER_LED", "3V3", "GND", None,
            ],
        )
    )
    b.add(passive(
        "C", "C1", "100nF X7R",
        "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm",
        170 if is_pyboard else 165,
        235 if is_pyboard else 155,
        "3V3", "GND",
    ))
    b.add(passive(
        "C_Polarized", "C2", "10uF 16V",
        "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",
        215 if is_pyboard else 185,
        235 if is_pyboard else 155,
        "5V", "GND",
    ))
    b.add(passive(
        "C", "C3", "100nF X7R",
        "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm",
        260 if is_pyboard else 205,
        235 if is_pyboard else 155,
        "5V", "GND",
    ))
    b.add(
        conn(
            "Conn_01x06",
            "J4",
            "STATION I/O",
            "Connector_Molex:Molex_Micro-Fit_3.0_43650-0600_1x06_P3.00mm_Horizontal",
            310 if is_pyboard else 235,
            240 if is_pyboard else 195,
            ["PTT_IN", "PTT_OUT", "INHIBIT", "GND", "3V3", None],
        )
    )
    b.note(
        "OE_N has a hardware pull-up. Loss of firmware or 3V3 releases every relay and K0 returns to NC bypass.",
        18,
        275 if is_pyboard else 210,
        1.3,
    )
    b.write(path)
    return b


class BoardBuilder:
    def __init__(
        self,
        width: float,
        height: float,
        title: str,
        paper: str = "A4",
        profile: str = "standard",
        revision: str = "REV A",
    ) -> None:
        self.width = width
        self.height = height
        self.paper = paper
        self.profile = profile
        self.board = pcbnew.BOARD()
        self.board.SetCopperLayerCount(2)
        settings = self.board.GetDesignSettings()
        settings.m_TrackMinWidth = pcbnew.FromMM(
            0.25 if profile == "pyboard" else 0.15
        )
        settings.m_MinClearance = pcbnew.FromMM(
            0.19 if profile == "pyboard" else 0.2
        )
        settings.m_CopperEdgeClearance = pcbnew.FromMM(0.5)
        self._configure_netclasses(profile)
        self.nets: dict[str, pcbnew.NETINFO_ITEM] = {}
        self.footprints: dict[str, pcbnew.FOOTPRINT] = {}
        self._outline()
        self.text(title, width / 2, 5, pcbnew.F_SilkS, 2.0)
        self.text(f"{revision}  •  PROTOTYPE  •  NO HOT SWITCHING", width / 2, height - 5,
                  pcbnew.F_SilkS, 1.5)

    def _configure_netclasses(self, profile: str) -> None:
        net_settings = self.board.GetDesignSettings().m_NetSettings

        default = pcbnew.NETCLASS("Default")
        default.SetClearance(pcbnew.FromMM(0.2))
        default.SetTrackWidth(pcbnew.FromMM(0.6 if profile == "pyboard" else 0.45))
        default.SetViaDiameter(pcbnew.FromMM(1.2 if profile == "pyboard" else 1.0))
        default.SetViaDrill(pcbnew.FromMM(0.6 if profile == "pyboard" else 0.5))
        net_settings.SetDefaultNetclass(default)

        rf_power = pcbnew.NETCLASS("RF_POWER")
        rf_power.SetClearance(pcbnew.FromMM(1.5))
        rf_power.SetTrackWidth(pcbnew.FromMM(5.0))
        rf_power.SetViaDiameter(pcbnew.FromMM(3.0))
        rf_power.SetViaDrill(pcbnew.FromMM(1.5))
        net_settings.SetNetclass("RF_POWER", rf_power)

        power = pcbnew.NETCLASS("POWER")
        power.SetClearance(pcbnew.FromMM(0.2))
        power.SetTrackWidth(pcbnew.FromMM(1.5 if profile == "pyboard" else 1.2))
        power.SetViaDiameter(pcbnew.FromMM(1.8 if profile == "pyboard" else 1.5))
        power.SetViaDrill(pcbnew.FromMM(0.9 if profile == "pyboard" else 0.8))
        net_settings.SetNetclass("POWER", power)

        analog = pcbnew.NETCLASS("ANALOG")
        # The ADS1115 VSSOP-10 has 0.50 mm pitch. The local 0.25 mm
        # fan-out therefore needs 0.19 mm clearance; the router still uses
        # a conservative 0.25 mm obstacle margin away from U1.
        analog.SetClearance(pcbnew.FromMM(0.19 if profile == "pyboard" else 0.2))
        analog.SetTrackWidth(pcbnew.FromMM(0.6 if profile == "pyboard" else 0.5))
        analog.SetViaDiameter(pcbnew.FromMM(1.2 if profile == "pyboard" else 1.0))
        analog.SetViaDrill(pcbnew.FromMM(0.6 if profile == "pyboard" else 0.5))
        net_settings.SetNetclass("ANALOG", analog)

        if profile == "pyboard":
            relay_power = pcbnew.NETCLASS("RELAY_POWER")
            relay_power.SetClearance(pcbnew.FromMM(0.2))
            relay_power.SetTrackWidth(pcbnew.FromMM(2.0))
            relay_power.SetViaDiameter(pcbnew.FromMM(2.0))
            relay_power.SetViaDrill(pcbnew.FromMM(1.0))
            net_settings.SetNetclass("RELAY_POWER", relay_power)

    def assign_netclass(self, net_name: str) -> None:
        if (
            net_name.startswith(("RADIO", "ANTENNA"))
            or net_name in {"DIRECT", "ANT_NODE", "CAP_BUS"}
            or re.fullmatch(r"(?:RF_L\d+_OUT|L\d+_A|C\d+_A)", net_name)
        ):
            netclass = "RF_POWER"
        elif self.profile == "pyboard" and net_name in {
            "VREL", "VIN_RAW", "VIN_FUSED",
        }:
            netclass = "RELAY_POWER"
        elif net_name in {
            "GND", "AGND", "VREL", "5V", "5V_RF", "3V3", "VIN_RAW",
            "VIN_FUSED",
        }:
            netclass = "POWER"
        elif net_name.startswith(
            ("FWD", "REV", "FREQ", "RF_TEMP", "VIN_ADC", "I2C_")
        ):
            netclass = "ANALOG"
        else:
            return
        classes = pcbnew.STRINGSET()
        classes.add(netclass)
        self.board.GetDesignSettings().m_NetSettings.SetNetclassLabelAssignment(
            net_name, classes
        )

    def _outline(self) -> None:
        corners = ((0, 0), (self.width, 0), (self.width, self.height), (0, self.height))
        for start, end in zip(corners, corners[1:] + corners[:1]):
            shape = pcbnew.PCB_SHAPE(self.board)
            shape.SetShape(pcbnew.SHAPE_T_SEGMENT)
            shape.SetStart(pcbnew.VECTOR2I_MM(*start))
            shape.SetEnd(pcbnew.VECTOR2I_MM(*end))
            shape.SetWidth(pcbnew.FromMM(0.5))
            shape.SetLayer(pcbnew.Edge_Cuts)
            self.board.Add(shape)

    def text(self, content: str, x: float, y: float, layer: int, size: float) -> None:
        text = pcbnew.PCB_TEXT(self.board)
        text.SetText(content)
        text.SetPosition(pcbnew.VECTOR2I_MM(x, y))
        text.SetLayer(layer)
        text.SetTextSize(pcbnew.VECTOR2I_MM(size, size))
        text.SetTextThickness(pcbnew.FromMM(max(0.25, size / 6)))
        text.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        self.board.Add(text)

    def net(self, name: str) -> pcbnew.NETINFO_ITEM:
        if name not in self.nets:
            item = pcbnew.NETINFO_ITEM(self.board, name)
            self.board.Add(item)
            self.nets[name] = item
            self.assign_netclass(name)
        return self.nets[name]

    @staticmethod
    def _footprint_parts(identifier: str) -> tuple[str, str]:
        if ":" not in identifier:
            raise ValueError(f"invalid footprint identifier {identifier!r}")
        return tuple(identifier.split(":", 1))  # type: ignore[return-value]

    def add(self, spec: SymbolSpec, x: float, y: float, rotation: float = 0.0) -> None:
        if not spec.on_board or not spec.footprint:
            return
        library, entry = self._footprint_parts(spec.footprint)
        if library == "AC_RF":
            library_path = ROOT / "hardware/libraries/AC_RF.pretty"
        else:
            library_path = FOOTPRINT_DIR / f"{library}.pretty"
        footprint = pcbnew.FootprintLoad(str(library_path), entry)
        if footprint is None:
            raise FileNotFoundError(f"footprint {spec.footprint}")
        footprint.SetReference(spec.reference)
        footprint.SetValue(spec.value)
        footprint.SetPosition(pcbnew.VECTOR2I_MM(x, y))
        footprint.SetOrientationDegrees(rotation)
        if library == "AC_RF" and entry.startswith(("L_", "Toroid_")):
            for item in footprint.GraphicalItems():
                if (
                    isinstance(item, pcbnew.PCB_SHAPE)
                    and item.GetShape() == pcbnew.SHAPE_T_CIRCLE
                ):
                    item.SetLayer(pcbnew.F_Fab)
        self.board.Add(footprint)
        for pad in footprint.Pads():
            net_name = spec.nets.get(str(pad.GetNumber()))
            if net_name:
                pad.SetNet(self.net(net_name))
        self.footprints[spec.reference] = footprint

    def mounting_hole(self, reference: str, x: float, y: float) -> None:
        footprint = pcbnew.FootprintLoad(
            str(FOOTPRINT_DIR / "MountingHole.pretty"), "MountingHole_3.2mm_M3"
        )
        if footprint is None:
            raise FileNotFoundError("MountingHole_3.2mm_M3")
        footprint.SetReference(reference)
        footprint.SetPosition(pcbnew.VECTOR2I_MM(x, y))
        footprint.Reference().SetVisible(False)
        self.board.Add(footprint)

    def _add_track(self, start: pcbnew.VECTOR2I, end: pcbnew.VECTOR2I,
                   net: pcbnew.NETINFO_ITEM, layer: int, width_mm: float,
                   locked: bool = False) -> None:
        if start == end:
            return
        track = pcbnew.PCB_TRACK(self.board)
        track.SetStart(start)
        track.SetEnd(end)
        track.SetNet(net)
        track.SetLayer(layer)
        track.SetWidth(pcbnew.FromMM(width_mm))
        track.SetLocked(locked)
        self.board.Add(track)

    def fanout_smd(
        self,
        reference: str,
        offset_mm: float = 3.0,
        pad_numbers: set[str] | None = None,
        track_width_mm: float = 0.2,
        via_diameter_mm: float = 0.6,
        via_drill_mm: float = 0.3,
    ) -> None:
        """Escape a two-sided fine-pitch package to staggered through vias."""
        footprint = self.footprints[reference]
        center = footprint.GetPosition()
        groups: dict[int, list[pcbnew.PAD]] = {-1: [], 1: []}
        for pad in footprint.Pads():
            if (
                not pad.GetNetname()
                or (
                    pad_numbers is not None
                    and str(pad.GetNumber()) not in pad_numbers
                )
            ):
                continue
            side = -1 if pad.GetPosition().x < center.x else 1
            groups[side].append(pad)

        for side, pads in groups.items():
            pads.sort(key=lambda item: item.GetPosition().y)
            middle = (len(pads) - 1) / 2
            for index, pad in enumerate(pads):
                start = pad.GetPosition()
                escape = pcbnew.VECTOR2I(
                    start.x + pcbnew.FromMM(side * 1.0),
                    start.y,
                )
                end = pcbnew.VECTOR2I(
                    start.x + pcbnew.FromMM(side * offset_mm),
                    center.y + pcbnew.FromMM((index - middle) * 1.5),
                )
                self._add_track(
                    start,
                    escape,
                    pad.GetNet(),
                    pcbnew.F_Cu,
                    track_width_mm,
                    locked=True,
                )
                self._add_track(
                    escape,
                    end,
                    pad.GetNet(),
                    pcbnew.F_Cu,
                    track_width_mm,
                    locked=True,
                )
                via = pcbnew.PCB_VIA(self.board)
                via.SetPosition(end)
                via.SetNet(pad.GetNet())
                via.SetWidth(pcbnew.F_Cu, pcbnew.FromMM(via_diameter_mm))
                via.SetWidth(pcbnew.B_Cu, pcbnew.FromMM(via_diameter_mm))
                via.SetDrill(pcbnew.FromMM(via_drill_mm))
                via.SetLocked(True)
                self.board.Add(via)

    def _route_style(self, name: str) -> tuple[int, float]:
        rf_prefixes = (
            "RADIO", "ANTENNA", "DIRECT", "ANT_NODE", "RF_L", "L1_A", "L2_A",
            "L3_A", "L4_A", "L5_A", "L6_A", "L7_A", "CAP_BUS", "C1_A", "C2_A",
            "C3_A", "C4_A", "C5_A", "C6_A", "C7_A",
        )
        if name.startswith(rf_prefixes):
            return pcbnew.F_Cu, 5.0
        if self.profile == "pyboard" and name in {
            "VREL", "VIN_RAW", "VIN_FUSED",
        }:
            return pcbnew.B_Cu, 2.0
        if name in {"GND", "VREL", "5V", "5V_RF", "3V3", "VIN_RAW", "VIN_FUSED"}:
            return pcbnew.B_Cu, 1.5 if self.profile == "pyboard" else 1.2
        if name.startswith(("FWD", "REV", "FREQ")):
            return pcbnew.F_Cu, 0.6 if self.profile == "pyboard" else 0.5
        # Distribute static control traces between layers to reduce crossings.
        layer = pcbnew.B_Cu if sum(name.encode("utf-8")) % 2 else pcbnew.F_Cu
        return layer, 0.6 if self.profile == "pyboard" else 0.45

    def route_all(self, skip: Iterable[str] = ("GND",)) -> None:
        skip_set = set(skip)
        pads_by_net: dict[str, list[pcbnew.PAD]] = {}
        for footprint in self.board.GetFootprints():
            for pad in footprint.Pads():
                name = pad.GetNetname()
                if name:
                    pads_by_net.setdefault(name, []).append(pad)
        for name, pads in sorted(pads_by_net.items()):
            if name in skip_set or len(pads) < 2:
                continue
            layer, width = self._route_style(name)
            # Shortest-link tree avoids a single long star route.
            connected = [pads.pop(0)]
            remaining = list(pads)
            while remaining:
                best = min(
                    (
                        (abs(a.GetPosition().x - b.GetPosition().x) +
                         abs(a.GetPosition().y - b.GetPosition().y), a, b)
                        for a in connected
                        for b in remaining
                    ),
                    key=lambda item: item[0],
                )
                _, start_pad, end_pad = best
                start = start_pad.GetPosition()
                end = end_pad.GetPosition()
                bend = pcbnew.VECTOR2I(end.x, start.y)
                self._add_track(start, bend, self.net(name), layer, width)
                self._add_track(bend, end, self.net(name), layer, width)
                connected.append(end_pad)
                remaining.remove(end_pad)

    def ground_zone(
        self,
        polygon: list[tuple[float, float]],
        clearance_mm: float = 0.5,
    ) -> None:
        if "GND" not in self.nets:
            return
        zone = pcbnew.ZONE(self.board)
        zone.SetLayer(pcbnew.B_Cu)
        zone.SetNet(self.nets["GND"])
        zone.SetLocalClearance(pcbnew.FromMM(clearance_mm))
        zone.SetMinThickness(pcbnew.FromMM(0.25))
        zone.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        outline = zone.Outline()
        outline.NewOutline()
        for x, y in polygon:
            outline.Append(pcbnew.VECTOR2I_MM(x, y))
        outline.Append(pcbnew.VECTOR2I_MM(*polygon[0]))
        self.board.Add(zone)

    def write(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        pcbnew.SaveBoard(str(path), self.board)
        # KiCad's Python binding does not expose PAGE_INFO in this build. Keep
        # the generated native file reproducible and large enough for 1:1 PDFs.
        board_text = path.read_text(encoding="utf-8")
        board_text = board_text.replace(
            '\t(paper "A4")',
            f'\t(paper "{self.paper}")',
            1,
        )
        path.write_text(board_text, encoding="utf-8")


def _specs_by_ref(builder: SchematicBuilder) -> dict[str, SymbolSpec]:
    return {spec.reference: spec for spec in builder.specs}


def build_rf_board(builder: SchematicBuilder, path: Path) -> None:
    specs = _specs_by_ref(builder)
    board = BoardBuilder(
        340,
        220,
        "AC-RF-100  •  1.8–30 MHz  •  100 W PEP",
        paper="A3",
    )
    fixed: dict[str, tuple[float, float, float]] = {
        "J1": (18, 27, 0), "T1": (48, 27, 0), "T2": (82, 27, 0),
        "K0": (122, 27, 0), "J2": (180, 27, 0), "J3": (320, 28, 90),
        "U1": (100, 70, 0), "U2": (200, 70, 0), "U3": (255, 72, 0),
        "U4": (235, 28, 0), "U5": (275, 28, 0),
        "U6": (235, 58, 0), "U7": (285, 58, 0),
        "K15": (25, 182, 90), "C26": (235, 88, 0),
        "R17": (255, 88, 0), "R18": (275, 88, 0), "R19": (295, 88, 0),
        "R20": (315, 88, 0), "TH1": (330, 88, 0),
        "R21": (327, 52, 90),
        "C27": (115, 82, 0), "C29": (125, 82, 0),
        "C28": (215, 82, 0), "C30": (225, 82, 0),
        "C31": (220, 50, 0), "C32": (305, 50, 0), "C33": (255, 82, 0),
    }
    for index in range(1, 8):
        fixed[f"K{index}"] = (28 + (index - 1) * 47, 112, 90)
        fixed[f"L{index}"] = (28 + (index - 1) * 47, 148, 0)
    for offset, index in enumerate(range(8, 15)):
        fixed[f"K{index}"] = (58 + offset * 42, 180, 90)
        fixed[f"C{offset + 1}"] = (58 + offset * 42, 207, 0)
    fixed.update(
        {
            "R1": (25, 55, 0), "R2": (50, 55, 0), "R3": (38, 75, 0),
            "R7": (73, 82, 0), "R4": (130, 60, 0), "R5": (160, 60, 0),
            "R6": (138, 75, 0), "R8": (173, 82, 0),
            "C20": (82, 90, 0), "C21": (94, 90, 0), "C24": (106, 90, 0),
            "C22": (182, 90, 0), "C23": (194, 90, 0), "C25": (206, 90, 0),
        }
    )

    unplaced = []
    for ref, spec in specs.items():
        if not spec.on_board or not spec.footprint:
            continue
        if ref not in fixed:
            unplaced.append(ref)
            continue
        board.add(spec, *fixed[ref])
    if unplaced:
        raise ValueError(f"RF board unplaced footprints: {unplaced}")
    for index, (x, y) in enumerate(
        ((8, 8), (85, 8), (170, 8), (255, 8), (332, 8),
         (8, 212), (170, 212), (332, 212)),
        start=1,
    ):
        board.mounting_hole(f"H{index}", x, y)
    board.text("DETECTOR SHIELD", 125, 102, pcbnew.F_SilkS, 1.3)
    board.text("NO COPPER PLANE UNDER INDUCTORS", 170, 167, pcbnew.F_SilkS, 1.3)
    board.fanout_smd("U1", pad_numbers={"4"})
    board.fanout_smd("U2", pad_numbers={"4"})
    board.fanout_smd("U3", pad_numbers={"1"})
    print("  RF: ground zone", flush=True)
    board.ground_zone(
        [(4, 4), (336, 4), (336, 100), (18, 100), (18, 172),
         (336, 172), (336, 216), (4, 216)],
        clearance_mm=1.5,
    )
    print("  RF: saving", flush=True)
    board.write(path)


def build_control_board(
    builder: SchematicBuilder,
    path: Path,
    controller: str = "pico",
) -> None:
    specs = _specs_by_ref(builder)
    title = (
        "AC-CTRL-F405  •  PYBOARD V1.1"
        if controller == "pyboard"
        else "AC-CTRL-100  •  RP2040 CONTROLLER"
    )
    board = BoardBuilder(
        160,
        100,
        title,
        profile="pyboard" if controller == "pyboard" else "standard",
        revision="REV B" if controller == "pyboard" else "REV A",
    )
    fixed: dict[str, tuple[float, float, float]] = {
        "J1": (12, 18, 90), "F1": (34, 18, 0), "Q1": (58, 18, 0),
        "D1": (78, 18, 0), "U6": (98, 18, 0), "A1": (60, 58, 90),
        "U1": (115, 62, 0), "J2": (145, 22, 90), "J3": (145, 58, 90),
        "J4": (145, 88, 90), "R13": (96, 78, 0), "R15": (120, 78, 0),
        "R16": (100, 90, 0), "C1": (108, 72, 0), "C2": (118, 32, 0),
        "C3": (130, 32, 0),
    }
    unplaced = []
    for ref, spec in specs.items():
        if not spec.on_board or not spec.footprint:
            continue
        if ref not in fixed:
            unplaced.append(ref)
            continue
        board.add(spec, *fixed[ref])
    if unplaced:
        raise ValueError(f"control board unplaced footprints: {unplaced}")
    for index, (x, y) in enumerate(((5, 5), (155, 5), (5, 95), (155, 95)), start=1):
        board.mounting_hole(f"H{index}", x, y)
    board.text("F1 2A • 11–15 VDC • NEGATIVE GROUND", 62, 30, pcbnew.F_SilkS, 1.1)
    if controller == "pyboard":
        board.text(
            "MMA7660/I2C1 RESERVED • ADS/PANEL ON I2C2",
            72,
            84,
            pcbnew.F_SilkS,
            0.9,
        )
    if controller == "pyboard":
        board.fanout_smd(
            "U1",
            track_width_mm=0.25,
            via_diameter_mm=0.8,
            via_drill_mm=0.4,
        )
    else:
        board.fanout_smd("U1")
    board.ground_zone(
        [(2, 2), (158, 2), (158, 98), (2, 98)],
        clearance_mm=0.2 if controller == "pyboard" else 0.5,
    )
    board.write(path)


def project_json(filename: str, profile: str = "standard") -> dict:
    project = {
        "board": {},
        "boards": [],
        "cvpcb": {},
        "erc": {},
        "libraries": {},
        "meta": {"filename": filename, "version": 1},
        "net_settings": {
            "classes": [
                {
                    "bus_width": 12,
                    "clearance": 0.2,
                    "diff_pair_gap": 0.25,
                    "diff_pair_via_gap": 0.25,
                    "diff_pair_width": 0.25,
                    "line_style": 0,
                    "microvia_diameter": 0.3,
                    "microvia_drill": 0.1,
                    "name": "Default",
                    "pcb_color": "rgba(0, 0, 0, 0.000)",
                    "schematic_color": "rgba(0, 0, 0, 0.000)",
                    "track_width": 0.5,
                    "via_diameter": 1.0,
                    "via_drill": 0.5,
                    "wire_width": 6,
                },
                {
                    "bus_width": 12,
                    "clearance": 1.5,
                    "diff_pair_gap": 0.5,
                    "diff_pair_via_gap": 0.5,
                    "diff_pair_width": 1.0,
                    "line_style": 0,
                    "microvia_diameter": 0.3,
                    "microvia_drill": 0.1,
                    "name": "RF_POWER",
                    "pcb_color": "rgba(255, 0, 0, 1.000)",
                    "schematic_color": "rgba(255, 0, 0, 1.000)",
                    "track_width": 8.0,
                    "via_diameter": 3.0,
                    "via_drill": 1.5,
                    "wire_width": 10,
                },
            ],
            "meta": {"version": 3},
            "net_colors": None,
            "netclass_assignments": None,
            "netclass_patterns": [],
        },
        "pcbnew": {},
        "schematic": {},
        "sheets": [],
        "text_variables": {},
    }
    if profile == "pyboard":
        default = project["net_settings"]["classes"][0]
        default.update(
            clearance=0.2,
            track_width=0.6,
            via_diameter=1.2,
            via_drill=0.6,
        )
        project["net_settings"]["classes"].extend(
            [
                {
                    **default,
                    "name": "ANALOG",
                    "clearance": 0.19,
                    "pcb_color": "rgba(0, 120, 255, 1.000)",
                    "track_width": 0.6,
                },
                {
                    **default,
                    "name": "POWER",
                    "clearance": 0.2,
                    "pcb_color": "rgba(255, 140, 0, 1.000)",
                    "track_width": 1.5,
                    "via_diameter": 1.8,
                    "via_drill": 0.9,
                },
                {
                    **default,
                    "name": "RELAY_POWER",
                    "clearance": 0.2,
                    "pcb_color": "rgba(255, 0, 0, 1.000)",
                    "track_width": 2.0,
                    "via_diameter": 2.0,
                    "via_drill": 1.0,
                },
            ]
        )
        project["net_settings"]["netclass_assignments"] = {
            "3V3": ["POWER"],
            "5V": ["POWER"],
            "FREQ": ["ANALOG"],
            "FWD_V": ["ANALOG"],
            "GND": ["POWER"],
            "I2C_SCL": ["ANALOG"],
            "I2C_SDA": ["ANALOG"],
            "REV_V": ["ANALOG"],
            "RF_TEMP": ["ANALOG"],
            "VIN_ADC": ["ANALOG"],
            "VIN_FUSED": ["RELAY_POWER"],
            "VIN_RAW": ["RELAY_POWER"],
            "VREL": ["RELAY_POWER"],
        }
    return project


def write_project(
    directory: Path,
    stem: str,
    profile: str = "standard",
) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / f"{stem}.kicad_pro").open("w", encoding="utf-8") as output:
        json.dump(
            project_json(f"{stem}.kicad_pro", profile),
            output,
            indent=2,
            sort_keys=True,
        )
        output.write("\n")


def write_custom_symbols() -> None:
    """Create a stable local Pico symbol from the installed KiCad library.

    kiutils 1.4.x intentionally ignores alternate pin-function metadata from
    KiCad 9. Keeping the round-tripped symbol in a project-local library makes
    the cached schematic and its source library identical while preserving all
    electrical pin types, numbers, names and graphics needed by this project.
    """
    source_library = SymbolLib.from_file(
        str(SYMBOL_DIR / "MCU_Module.kicad_sym")
    )
    pico = copy.deepcopy(
        next(
            symbol
            for symbol in source_library.symbols
            if symbol.entryName == "RaspberryPi_Pico"
        )
    )
    pico.libraryNickname = None
    output = CUSTOM_SYMBOL_DIR / "AC_MCU.kicad_sym"
    output.parent.mkdir(parents=True, exist_ok=True)
    SymbolLib(
        version="20231120",
        generator="antenna-coupler",
        symbols=[pico],
    ).to_file(str(output), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--schematics-only",
        action="store_true",
        help="regenerate projects and schematics without replacing routed PCBs",
    )
    parser.add_argument(
        "--pyboard-only",
        action="store_true",
        help="generate only the Pyboard v1.1 control-board variant",
    )
    args = parser.parse_args()
    write_custom_symbols()
    if args.pyboard_only:
        pyboard_dir = ROOT / "hardware/control-board-pyboard"
        if not args.schematics_only:
            write_project(
                pyboard_dir,
                "antenna-coupler-control-pyboard",
                profile="pyboard",
            )
        print("generating Pyboard control schematic", flush=True)
        pyboard_control = build_control_schematic(
            pyboard_dir / "antenna-coupler-control-pyboard.kicad_sch",
            controller="pyboard",
        )
        if not args.schematics_only:
            print("generating Pyboard control PCB", flush=True)
            build_control_board(
                pyboard_control,
                pyboard_dir / "antenna-coupler-control-pyboard.kicad_pcb",
                controller="pyboard",
            )
            print("generated native Pyboard KiCad schematic and PCB")
        else:
            print("generated native Pyboard schematic; routed PCB preserved")
        return 0
    rf_dir = ROOT / "hardware/rf-board"
    control_dir = ROOT / "hardware/control-board"
    pyboard_dir = ROOT / "hardware/control-board-pyboard"
    if not args.schematics_only:
        write_project(rf_dir, "antenna-coupler-rf")
        write_project(control_dir, "antenna-coupler-control")
        write_project(
            pyboard_dir,
            "antenna-coupler-control-pyboard",
            profile="pyboard",
        )
    print("generating RF schematic", flush=True)
    rf = build_rf_schematic(rf_dir / "antenna-coupler-rf.kicad_sch")
    print("generating control schematic", flush=True)
    control = build_control_schematic(
        control_dir / "antenna-coupler-control.kicad_sch"
    )
    print("generating Pyboard control schematic", flush=True)
    pyboard_control = build_control_schematic(
        pyboard_dir / "antenna-coupler-control-pyboard.kicad_sch",
        controller="pyboard",
    )
    if not args.schematics_only:
        print("generating RF PCB", flush=True)
        build_rf_board(rf, rf_dir / "antenna-coupler-rf.kicad_pcb")
        print("generating control PCB", flush=True)
        build_control_board(
            control, control_dir / "antenna-coupler-control.kicad_pcb"
        )
        print("generating Pyboard control PCB", flush=True)
        build_control_board(
            pyboard_control,
            pyboard_dir / "antenna-coupler-control-pyboard.kicad_pcb",
            controller="pyboard",
        )
        print("generated native KiCad schematics and PCBs")
    else:
        print("generated native KiCad schematics; routed PCBs preserved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
