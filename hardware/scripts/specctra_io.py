#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Export KiCad boards to DSN or import routed SES sessions."""

from __future__ import annotations

import argparse
from pathlib import Path

import pcbnew


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("export", "import"))
    parser.add_argument("board", type=Path)
    parser.add_argument("exchange", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    board_path = args.board.resolve()
    exchange_path = args.exchange.resolve()
    board = pcbnew.LoadBoard(str(board_path))

    if args.operation == "export":
        # Route every GND connection explicitly. The copper zone remains in
        # the native board and is refilled after SES import; omitting it from
        # DSN prevents the router from treating disconnected plane fragments
        # as completed connections.
        for zone in list(board.Zones()):
            board.Remove(zone)
        exchange_path.parent.mkdir(parents=True, exist_ok=True)
        if not pcbnew.ExportSpecctraDSN(board, str(exchange_path)):
            raise RuntimeError(f"falha ao exportar {exchange_path}")
    else:
        if not pcbnew.ImportSpecctraSES(board, str(exchange_path)):
            raise RuntimeError(f"falha ao importar {exchange_path}")
        pcbnew.SaveBoard(str(board_path), board)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
