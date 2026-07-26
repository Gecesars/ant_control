#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Apply deterministic presentation cleanup to a generated KiCad board."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import pcbnew


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("board", type=Path)
    args = parser.parse_args()

    board_path = args.board.resolve()
    board = pcbnew.LoadBoard(str(board_path))
    tracks = list(board.GetTracks())
    remove_items: list[pcbnew.BOARD_ITEM] = []
    for footprint in board.GetFootprints():
        reference = footprint.GetReference()
        if reference.startswith("H"):
            footprint.Reference().SetVisible(False)
        if reference.startswith(("L", "T")):
            for item in footprint.GraphicalItems():
                if (
                    isinstance(item, pcbnew.PCB_SHAPE)
                    and item.GetLayer() == pcbnew.F_SilkS
                    and item.GetShape() == pcbnew.SHAPE_T_CIRCLE
                ):
                    item.SetLayer(pcbnew.F_Fab)
    # SMD fanouts are generated before routing. If Freerouting connects the pad
    # directly on F.Cu, the locked escape via is left touching copper on only
    # one layer. Remove that generator-owned spur; retain it whenever a B.Cu
    # route actually uses the via.
    escape_nets = {
        "FREQ",
        "FWD_V",
        "REV_V",
        "RF_TEMP",
        "VIN_ADC",
        "I2C_SDA",
        "I2C_SCL",
    }

    def point_key(position: pcbnew.VECTOR2I) -> tuple[int, int]:
        return position.x, position.y

    # complete_routes.py may revisit the same layer transition after importing
    # a partially routed session. Keep one physical via at each exact net,
    # position and geometry tuple.
    seen_vias: set[tuple[int, int, int, int, int]] = set()
    for via in tracks:
        if not isinstance(via, pcbnew.PCB_VIA):
            continue
        position = via.GetPosition()
        key = (
            via.GetNetCode(),
            position.x,
            position.y,
            via.GetWidth(pcbnew.F_Cu),
            via.GetDrillValue(),
        )
        if key in seen_vias:
            remove_items.append(via)
        else:
            seen_vias.add(key)

    for via in tracks:
        if (
            not isinstance(via, pcbnew.PCB_VIA)
            or not via.IsLocked()
            or via.GetNetname() not in escape_nets
            or via in remove_items
        ):
            continue
        via_key = point_key(via.GetPosition())
        connected_layers = {
            item.GetLayer()
            for item in tracks
            if not isinstance(item, pcbnew.PCB_VIA)
            and item.GetNetname() == via.GetNetname()
            and via_key in {
                point_key(item.GetStart()),
                point_key(item.GetEnd()),
            }
        }
        if len(connected_layers) >= 2:
            continue
        remove_items.append(via)
        frontier = {via_key}
        changed = True
        while changed:
            changed = False
            for item in tracks:
                if (
                    isinstance(item, pcbnew.PCB_VIA)
                    or not item.IsLocked()
                    or item.GetNetname() != via.GetNetname()
                    or pcbnew.ToMM(item.GetWidth()) > 0.21
                    or item in remove_items
                ):
                    continue
                endpoints = {
                    point_key(item.GetStart()),
                    point_key(item.GetEnd()),
                }
                if endpoints & frontier:
                    remove_items.append(item)
                    frontier.update(endpoints)
                    changed = True
    for item in remove_items:
        board.Remove(item)
    pcbnew.SaveBoard(str(board_path), board)
    # KiCad 9's SWIG bindings can crash while destroying objects previously
    # passed to BOARD.Remove(), after the board has already been saved. Bypass
    # interpreter teardown so automated routing remains deterministic.
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)


if __name__ == "__main__":
    raise SystemExit(main())
