#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Derive the Pyboard v1.1 purchase BOM from the Rev A canonical BOM."""

from __future__ import annotations

import csv
from pathlib import Path


def main() -> int:
    project = Path(__file__).resolve().parents[1]
    source = project / "hardware" / "bom" / "antenna-coupler-rev-a.csv"
    destination = (
        project
        / "hardware"
        / "bom"
        / "antenna-coupler-pyboard-v1.1.csv"
    )

    with source.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        fieldnames = reader.fieldnames
        if fieldnames is None:
            raise ValueError(f"{source}: missing CSV header")
        rows = list(reader)

    matches = [
        row
        for row in rows
        if row["assembly"] == "CTRL" and row["references"] == "A1"
    ]
    if len(matches) != 1:
        raise ValueError(
            f"{source}: expected one CTRL/A1 row, found {len(matches)}"
        )

    matches[0].update(
        {
            "value": "MicroPython Pyboard v1.1",
            "manufacturer": "MicroPython",
            "mpn": "PYBv1.1",
            "footprint": "AC_RF:Pyboard_v1.1_Dual_1x16",
            "rating": "STM32F405RG 168 MHz; 1 MB flash; 192 KB RAM",
            "critical": "yes",
            "datasheet_url": (
                "https://docs.micropython.org/en/latest/"
                "pyboard/hardware/index.html"
            ),
            "notes": (
                "Socketed module; preserve USB/microSD; MMA7660 is a "
                "3-axis accelerometer, not a full IMU"
            ),
        }
    )

    with destination.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=fieldnames, lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
