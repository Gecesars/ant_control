#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import argparse
import csv
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REQUIRED = {
    "assembly",
    "references",
    "quantity",
    "value",
    "manufacturer",
    "mpn",
    "footprint",
    "rating",
    "critical",
    "notes",
}


def expand_references(group: str) -> list[str]:
    match = re.fullmatch(r"([A-Z]+)(\d+)-([A-Z]+)(\d+)", group)
    if not match:
        return [group]
    first_prefix, first_number, last_prefix, last_number = match.groups()
    if first_prefix != last_prefix:
        raise ValueError(f"unsupported mixed-prefix range {group}")
    start, end = int(first_number), int(last_number)
    if start > end:
        raise ValueError(f"descending reference range {group}")
    return [f"{first_prefix}{number}" for number in range(start, end + 1)]


def netlist_references(path: Path) -> set[str]:
    root = ET.parse(path).getroot()
    return {
        component.attrib["ref"]
        for component in root.findall("./components/comp")
        if component.findtext("footprint", default="").strip()
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bom", type=Path)
    parser.add_argument("--rf-netlist", type=Path)
    parser.add_argument("--control-netlist", type=Path)
    args = parser.parse_args()
    path = args.bom
    with path.open(newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            print(f"missing columns: {sorted(missing)}", file=sys.stderr)
            return 1
        errors: list[str] = []
        seen: set[tuple[str, str]] = set()
        board_references: dict[str, set[str]] = {"RF": set(), "CTRL": set()}
        rows = 0
        for line, row in enumerate(reader, start=2):
            rows += 1
            key = (row["assembly"], row["references"])
            if key in seen:
                errors.append(f"line {line}: duplicate reference group {key}")
            seen.add(key)
            try:
                quantity = int(row["quantity"])
                if quantity <= 0:
                    raise ValueError
            except ValueError:
                errors.append(f"line {line}: invalid quantity")
                quantity = 0
            if row["assembly"] in board_references:
                try:
                    expanded = expand_references(row["references"])
                except ValueError as error:
                    errors.append(f"line {line}: {error}")
                    expanded = []
                if len(expanded) != quantity:
                    errors.append(
                        f"line {line}: quantity {quantity} does not match "
                        f"{len(expanded)} references"
                    )
                duplicates = board_references[row["assembly"]] & set(expanded)
                if duplicates:
                    errors.append(
                        f"line {line}: repeated references "
                        f"{', '.join(sorted(duplicates))}"
                    )
                board_references[row["assembly"]].update(expanded)
            for field in ("assembly", "references", "value", "footprint"):
                if not row[field].strip():
                    errors.append(f"line {line}: blank {field}")
            if row["critical"].lower() not in {"yes", "no"}:
                errors.append(f"line {line}: critical must be yes/no")
        if rows == 0:
            errors.append("BOM has no rows")
        for assembly, netlist in (
            ("RF", args.rf_netlist),
            ("CTRL", args.control_netlist),
        ):
            if netlist is None:
                continue
            expected = netlist_references(netlist)
            actual = board_references[assembly]
            if missing := sorted(expected - actual):
                errors.append(
                    f"{assembly}: missing BOM references {', '.join(missing)}"
                )
            if extra := sorted(actual - expected):
                errors.append(
                    f"{assembly}: BOM references absent from schematic "
                    f"{', '.join(extra)}"
                )
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"BOM valid: {rows} line items")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
