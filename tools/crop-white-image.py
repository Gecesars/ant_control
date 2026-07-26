#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Crop a rendered schematic to its visible drawing with a safe white margin."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageChops


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--padding", type=int, default=60)
    args = parser.parse_args()

    image = Image.open(args.source).convert("RGB")
    background = Image.new("RGB", image.size, "white")
    difference = ImageChops.difference(image, background).convert("L")
    # Ignore faint PDF antialiasing noise while preserving thin schematic ink.
    difference = difference.point(lambda value: 255 if value > 12 else 0)
    bounds = difference.getbbox()
    if bounds is None:
        raise RuntimeError(f"{args.source}: no visible drawing found")

    left, top, right, bottom = bounds
    padding = max(0, args.padding)
    crop = (
        max(0, left - padding),
        max(0, top - padding),
        min(image.width, right + padding),
        min(image.height, bottom + padding),
    )
    args.destination.parent.mkdir(parents=True, exist_ok=True)
    image.crop(crop).save(args.destination, optimize=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
