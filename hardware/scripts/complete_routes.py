#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Complete the few connections intentionally left to deterministic routing."""

from __future__ import annotations

import argparse
import heapq
import math
from pathlib import Path

import numpy as np
import pcbnew
from shapely import intersects_xy
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union


def point(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I_MM(x, y)


def coordinates(vector: pcbnew.VECTOR2I) -> tuple[float, float]:
    return pcbnew.ToMM(vector.x), pcbnew.ToMM(vector.y)


def pad(board: pcbnew.BOARD, reference: str, number: str) -> pcbnew.PAD:
    footprint = board.FindFootprintByReference(reference)
    if footprint is None:
        raise KeyError(reference)
    result = footprint.FindPadByNumber(number)
    if result is None:
        raise KeyError(f"{reference}-{number}")
    return result


def add_track(
    board: pcbnew.BOARD,
    net: pcbnew.NETINFO_ITEM,
    start: pcbnew.VECTOR2I,
    end: pcbnew.VECTOR2I,
    layer: int,
    width_mm: float,
) -> None:
    if start == end:
        return
    track = pcbnew.PCB_TRACK(board)
    track.SetStart(start)
    track.SetEnd(end)
    track.SetNet(net)
    track.SetLayer(layer)
    track.SetWidth(pcbnew.FromMM(width_mm))
    track.SetLocked(True)
    board.Add(track)


def add_via(
    board: pcbnew.BOARD,
    net_name: str,
    position: pcbnew.VECTOR2I,
    diameter_mm: float = 0.8,
    drill_mm: float = 0.4,
) -> None:
    net = board.FindNet(net_name)
    if net is None:
        raise KeyError(net_name)
    via = pcbnew.PCB_VIA(board)
    via.SetPosition(position)
    via.SetNet(net)
    via.SetWidth(pcbnew.F_Cu, pcbnew.FromMM(diameter_mm))
    via.SetWidth(pcbnew.B_Cu, pcbnew.FromMM(diameter_mm))
    via.SetDrill(pcbnew.FromMM(drill_mm))
    via.SetLocked(True)
    board.Add(via)


def obstacle_shapes(
    board: pcbnew.BOARD,
    net_name: str,
    width_mm: float,
    clearance_mm: float,
) -> list:
    result: list[list] = [[], []]
    layers = (pcbnew.F_Cu, pcbnew.B_Cu)
    trace_radius = width_mm / 2

    def item_clearance(item_net: str) -> float:
        if clearance_mm <= 1.0:
            return clearance_mm
        if (
            item_net.startswith(("RADIO", "ANTENNA"))
            or item_net in {"DIRECT", "ANT_NODE", "CAP_BUS"}
            or (
                item_net.startswith(("RF_L", "L", "C"))
                and item_net.endswith(("_OUT", "_A"))
            )
        ):
            return clearance_mm
        return 0.3

    for footprint in board.GetFootprints():
        for item in footprint.Pads():
            if item.GetNetname() == net_name:
                continue
            bounds = item.GetBoundingBox()
            margin = trace_radius + item_clearance(item.GetNetname())
            geometry = box(
                pcbnew.ToMM(bounds.GetX()) - margin,
                pcbnew.ToMM(bounds.GetY()) - margin,
                pcbnew.ToMM(bounds.GetRight()) + margin,
                pcbnew.ToMM(bounds.GetBottom()) + margin,
            )
            for index, layer in enumerate(layers):
                if item.IsOnLayer(layer):
                    result[index].append(geometry)

    for item in board.GetTracks():
        if item.GetNetname() == net_name:
            continue
        if isinstance(item, pcbnew.PCB_VIA):
            x, y = coordinates(item.GetPosition())
            radius = pcbnew.ToMM(item.GetWidth(pcbnew.F_Cu)) / 2
            geometry = Point(x, y).buffer(
                radius + trace_radius + item_clearance(item.GetNetname())
            )
            result[0].append(geometry)
            result[1].append(geometry)
        else:
            radius = pcbnew.ToMM(item.GetWidth()) / 2
            geometry = LineString(
                (coordinates(item.GetStart()), coordinates(item.GetEnd()))
            ).buffer(
                radius + trace_radius + item_clearance(item.GetNetname()),
                cap_style="round",
            )
            index = 0 if item.GetLayer() == pcbnew.F_Cu else 1
            result[index].append(geometry)

    # Honor footprint track keepouts, notably the Pico antenna area.
    for footprint in board.GetFootprints():
        for zone in footprint.Zones():
            if not zone.GetIsRuleArea() or not zone.GetDoNotAllowTracks():
                continue
            bounds = zone.GetBoundingBox()
            geometry = box(
                pcbnew.ToMM(bounds.GetX()) - trace_radius,
                pcbnew.ToMM(bounds.GetY()) - trace_radius,
                pcbnew.ToMM(bounds.GetRight()) + trace_radius,
                pcbnew.ToMM(bounds.GetBottom()) + trace_radius,
            )
            for index, layer in enumerate(layers):
                if zone.IsOnLayer(layer):
                    result[index].append(geometry)

    return [unary_union(items) for items in result]


def simplify(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if len(points) < 3:
        return points
    result = [points[0]]
    for current, following in zip(points[1:-1], points[2:]):
        previous = result[-1]
        cross = (
            (current[0] - previous[0]) * (following[1] - current[1])
            - (current[1] - previous[1]) * (following[0] - current[0])
        )
        if abs(cross) > 1e-9:
            result.append(current)
    result.append(points[-1])
    return result


def are_connected(
    board: pcbnew.BOARD,
    net_name: str,
    start: pcbnew.VECTOR2I,
    goal: pcbnew.VECTOR2I,
) -> bool:
    """Check trace/via/pad connectivity using exact KiCad anchor coordinates."""
    parent: dict[tuple[int, int], tuple[int, int]] = {}

    def key(position: pcbnew.VECTOR2I) -> tuple[int, int]:
        return position.x, position.y

    def find(item: tuple[int, int]) -> tuple[int, int]:
        parent.setdefault(item, item)
        while parent[item] != item:
            parent[item] = parent[parent[item]]
            item = parent[item]
        return item

    def union(first: tuple[int, int], second: tuple[int, int]) -> None:
        first_root, second_root = find(first), find(second)
        if first_root != second_root:
            parent[second_root] = first_root

    for item in board.GetTracks():
        if item.GetNetname() != net_name:
            continue
        if isinstance(item, pcbnew.PCB_VIA):
            find(key(item.GetPosition()))
        else:
            union(key(item.GetStart()), key(item.GetEnd()))
    for footprint in board.GetFootprints():
        for item in footprint.Pads():
            if item.GetNetname() == net_name:
                find(key(item.GetPosition()))
    return find(key(start)) == find(key(goal))


def autoroute_connection(
    board: pcbnew.BOARD,
    net_name: str,
    start: pcbnew.VECTOR2I,
    goal: pcbnew.VECTOR2I,
    width_mm: float,
    start_layers: tuple[int, ...] = (0, 1),
    step_mm: float = 0.5,
    clearance_mm: float = 0.3,
    via_diameter_mm: float = 0.8,
    via_drill_mm: float = 0.4,
) -> None:
    """Route one residual connection on a conservative two-layer grid."""
    bounds = board.GetBoardEdgesBoundingBox()
    width = pcbnew.ToMM(bounds.GetWidth())
    height = pcbnew.ToMM(bounds.GetHeight())
    nx = round(width / step_mm) + 1
    ny = round(height / step_mm) + 1

    xs = np.arange(nx, dtype=float) * step_mm
    ys = np.arange(ny, dtype=float) * step_mm
    xx, yy = np.meshgrid(xs, ys)
    shapes = obstacle_shapes(board, net_name, width_mm, clearance_mm)
    via_shapes = obstacle_shapes(
        board,
        net_name,
        via_diameter_mm,
        clearance_mm,
    )
    blocked = np.stack(
        [
            intersects_xy(shape, xx, yy)
            if not shape.is_empty
            else np.zeros((ny, nx), dtype=bool)
            for shape in shapes
        ]
    )
    via_blocked = np.stack(
        [
            intersects_xy(shape, xx, yy)
            if not shape.is_empty
            else np.zeros((ny, nx), dtype=bool)
            for shape in via_shapes
        ]
    )
    edge = max(1, math.ceil((width_mm / 2 + 0.5) / step_mm))
    blocked[:, :edge, :] = True
    blocked[:, -edge:, :] = True
    blocked[:, :, :edge] = True
    blocked[:, :, -edge:] = True

    sx, sy = coordinates(start)
    gx, gy = coordinates(goal)
    start_cell = (round(sy / step_mm), round(sx / step_mm))
    goal_cell = (round(gy / step_mm), round(gx / step_mm))
    for layer in range(2):
        blocked[layer, start_cell[0], start_cell[1]] = False
        blocked[layer, goal_cell[0], goal_cell[1]] = False

    frontier: list[tuple[float, float, tuple[int, int, int]]] = []
    costs: dict[tuple[int, int, int], float] = {}
    parents: dict[
        tuple[int, int, int], tuple[int, int, int] | None
    ] = {}
    for layer in start_layers:
        state = (layer, start_cell[0], start_cell[1])
        costs[state] = 0.0
        parents[state] = None
        heapq.heappush(frontier, (0.0, 0.0, state))

    moves = (
        (-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
        (-1, -1, math.sqrt(2)), (-1, 1, math.sqrt(2)),
        (1, -1, math.sqrt(2)), (1, 1, math.sqrt(2)),
    )
    final: tuple[int, int, int] | None = None
    while frontier:
        _, cost, state = heapq.heappop(frontier)
        if cost != costs.get(state):
            continue
        layer, row, column = state
        if (row, column) == goal_cell:
            final = state
            break

        candidates: list[tuple[tuple[int, int, int], float]] = []
        for dr, dc, move_cost in moves:
            nr, nc = row + dr, column + dc
            if not (0 <= nr < ny and 0 <= nc < nx):
                continue
            if blocked[layer, nr, nc]:
                continue
            if dr and dc and (
                blocked[layer, row + dr, column]
                or blocked[layer, row, column + dc]
            ):
                continue
            candidates.append(((layer, nr, nc), move_cost))
        other = 1 - layer
        if (
            not via_blocked[layer, row, column]
            and not via_blocked[other, row, column]
        ):
            candidates.append(((other, row, column), 8.0))

        for next_state, move_cost in candidates:
            next_cost = cost + move_cost
            if next_cost >= costs.get(next_state, math.inf):
                continue
            costs[next_state] = next_cost
            parents[next_state] = state
            _, nr, nc = next_state
            heuristic = math.hypot(
                nr - goal_cell[0], nc - goal_cell[1]
            )
            heapq.heappush(
                frontier, (next_cost + heuristic, next_cost, next_state)
            )

    if final is None:
        raise RuntimeError(f"A* could not route {net_name}")

    states = []
    cursor: tuple[int, int, int] | None = final
    while cursor is not None:
        states.append(cursor)
        cursor = parents[cursor]
    states.reverse()

    net = board.FindNet(net_name)
    if net is None:
        raise KeyError(net_name)
    layer_ids = (pcbnew.F_Cu, pcbnew.B_Cu)
    run_layer = states[0][0]
    run_points: list[tuple[float, float]] = [(sx, sy)]
    for prior, current in zip(states, states[1:]):
        prior_layer, _, _ = prior
        layer, row, column = current
        coordinate = (column * step_mm, row * step_mm)
        if layer != prior_layer:
            run_points.append(coordinate)
            reduced = simplify(run_points)
            for first, second in zip(reduced, reduced[1:]):
                add_track(
                    board,
                    net,
                    point(*first),
                    point(*second),
                    layer_ids[run_layer],
                    width_mm,
                )
            add_via(
                board,
                net_name,
                point(*coordinate),
                diameter_mm=via_diameter_mm,
                drill_mm=via_drill_mm,
            )
            run_layer = layer
            run_points = [coordinate]
        else:
            run_points.append(coordinate)
    run_points.append((gx, gy))
    reduced = simplify(run_points)
    for first, second in zip(reduced, reduced[1:]):
        add_track(
            board,
            net,
            point(*first),
            point(*second),
            layer_ids[run_layer],
            width_mm,
        )


def ensure_connection(
    board: pcbnew.BOARD,
    net_name: str,
    start: pcbnew.VECTOR2I,
    goal: pcbnew.VECTOR2I,
    width_mm: float,
    **kwargs,
) -> None:
    if not are_connected(board, net_name, start, goal):
        autoroute_connection(
            board, net_name, start, goal, width_mm, **kwargs
        )


def escape_via_position(
    board: pcbnew.BOARD,
    net_name: str,
    source_pad: pcbnew.PAD,
) -> pcbnew.VECTOR2I:
    """Return the local 0.8 mm VSSOP fan-out via nearest to one source pad."""
    candidates = [
        item
        for item in board.GetTracks()
        if isinstance(item, pcbnew.PCB_VIA)
        and item.GetNetname() == net_name
        and item.IsLocked()
        and pcbnew.ToMM(item.GetWidth(pcbnew.F_Cu)) <= 0.81
    ]
    if not candidates:
        source = source_pad.GetPosition()
        narrow_tracks = [
            item
            for item in board.GetTracks()
            if not isinstance(item, pcbnew.PCB_VIA)
            and item.GetNetname() == net_name
            and item.IsLocked()
            and pcbnew.ToMM(item.GetWidth()) <= 0.26
            and (
                item.GetStart() == source
                or item.GetEnd() == source
                or abs(item.GetStart().x - source.x) <= pcbnew.FromMM(4.0)
                and abs(item.GetStart().y - source.y) <= pcbnew.FromMM(4.0)
                or abs(item.GetEnd().x - source.x) <= pcbnew.FromMM(4.0)
                and abs(item.GetEnd().y - source.y) <= pcbnew.FromMM(4.0)
            )
        ]
        if not narrow_tracks:
            if any(
                not isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == net_name
                and (
                    source == item.GetStart()
                    or source == item.GetEnd()
                )
                for item in board.GetTracks()
            ):
                # Freerouting may replace the generated fan-out with a valid
                # direct connection from the SMD pad. In that case the source
                # pad itself is the correct connectivity anchor.
                return source
            footprint = source_pad.GetParentFootprint()
            center = footprint.GetPosition()
            side = -1 if source.x < center.x else 1
            side_pads = sorted(
                (
                    item
                    for item in footprint.Pads()
                    if item.GetNetname()
                    and (
                        -1 if item.GetPosition().x < center.x else 1
                    )
                    == side
                ),
                key=lambda item: item.GetPosition().y,
            )
            index = side_pads.index(source_pad)
            middle = (len(side_pads) - 1) / 2
            first = pcbnew.VECTOR2I(
                source.x + pcbnew.FromMM(side * 1.0),
                source.y,
            )
            escape = pcbnew.VECTOR2I(
                source.x + pcbnew.FromMM(side * 3.0),
                center.y + pcbnew.FromMM((index - middle) * 1.5),
            )
            net = board.FindNet(net_name)
            if net is None:
                raise KeyError(net_name)
            add_track(
                board,
                net,
                source,
                first,
                pcbnew.F_Cu,
                0.25,
            )
            add_track(
                board,
                net,
                first,
                escape,
                pcbnew.F_Cu,
                0.25,
            )
            add_via(
                board,
                net_name,
                escape,
                diameter_mm=0.8,
                drill_mm=0.4,
            )
            return escape
        endpoints = [
            position
            for track in narrow_tracks
            for position in (track.GetStart(), track.GetEnd())
        ]
        escape = max(
            endpoints,
            key=lambda position: (
                position.x - source.x
            ) ** 2 + (
                position.y - source.y
            ) ** 2,
        )
        add_via(
            board,
            net_name,
            escape,
            diameter_mm=0.8,
            drill_mm=0.4,
        )
        return escape
    source = source_pad.GetPosition()
    return min(
        candidates,
        key=lambda item: (
            item.GetPosition().x - source.x
        ) ** 2 + (
            item.GetPosition().y - source.y
        ) ** 2,
    ).GetPosition()


def complete_rf(board: pcbnew.BOARD) -> None:
    ensure_connection(
        board,
        "GND",
        pad(board, "U3", "2").GetPosition(),
        pad(board, "U6", "9").GetPosition(),
        0.2,
        start_layers=(0,),
    )
    for net_name, source, connector_pin in (
        ("FWD_V", ("U1", "4"), "9"),
        ("FREQ", ("U3", "1"), "11"),
    ):
        escape_vias = [
            item
            for item in board.GetTracks()
            if isinstance(item, pcbnew.PCB_VIA)
            and item.GetNetname() == net_name
            and item.IsLocked()
            and pcbnew.ToMM(item.GetWidth(pcbnew.F_Cu)) <= 0.61
        ]
        if len(escape_vias) > 1:
            raise RuntimeError(
                f"expected at most one locked {net_name} escape via, got "
                f"{len(escape_vias)}"
            )
        start = (
            escape_vias[0].GetPosition()
            if escape_vias
            else pad(board, *source).GetPosition()
        )
        ensure_connection(
            board,
            net_name,
            start,
            pad(board, "J3", connector_pin).GetPosition(),
            0.5,
            clearance_mm=1.6,
            start_layers=(0, 1) if is_pyboard or escape_vias else (0,),
        )

    for net_name, first, second, width in (
        ("3V3", ("C31", "1"), ("U4", "10"), 1.2),
        ("3V3", ("C32", "1"), ("U5", "10"), 1.2),
        ("SR5", ("U4", "5"), ("U6", "6"), 0.45),
        ("SR13", ("U5", "5"), ("U7", "6"), 0.45),
    ):
        ensure_connection(
            board,
            net_name,
            pad(board, *first).GetPosition(),
            pad(board, *second).GetPosition(),
            width,
        )
    ensure_connection(
        board,
        "DRV0",
        pad(board, "K1", "2").GetPosition(),
        pad(board, "U6", "18").GetPosition(),
        0.45,
        clearance_mm=1.6,
    )
    ensure_connection(
        board,
        "FWD_RAW",
        pad(board, "C26", "1").GetPosition(),
        pad(board, "T2", "3").GetPosition(),
        0.5,
        clearance_mm=1.6,
    )


def complete_control(
    board: pcbnew.BOARD,
    controller: str = "pico",
) -> None:
    is_pyboard = controller == "pyboard"
    controller_pins = (
        {"I2C_SDA": "10", "I2C_SCL": "9", "GND": "14", "FREQ": "32"}
        if is_pyboard
        else {"I2C_SDA": "11", "I2C_SCL": "12", "GND": "3", "FREQ": "9"}
    )
    for net_name, adc_pin, panel_pin in (
        ("I2C_SDA", "9", "3"),
        ("I2C_SCL", "10", "4"),
    ):
        routing = (
            {
                "width_mm": 0.6,
                "clearance_mm": 0.21,
                "via_diameter_mm": 1.2,
                "via_drill_mm": 0.6,
            }
            if is_pyboard
            else {"width_mm": 0.2}
        )
        ensure_connection(
            board,
            net_name,
            pad(board, "A1", controller_pins[net_name]).GetPosition(),
            pad(board, "J3", panel_pin).GetPosition(),
            **routing,
        )
        adc_source = pad(board, "U1", adc_pin)
        ensure_connection(
            board,
            net_name,
            (
                escape_via_position(board, net_name, adc_source)
                if is_pyboard
                else adc_source.GetPosition()
            ),
            pad(board, "J3", panel_pin).GetPosition(),
            **routing,
            start_layers=(0, 1) if is_pyboard else (0,),
            step_mm=0.5 if is_pyboard else 0.25,
        )
    ground_source = pad(board, "U1", "3")
    ensure_connection(
        board,
        "GND",
        (
            escape_via_position(board, "GND", ground_source)
            if is_pyboard
            else ground_source.GetPosition()
        ),
        pad(board, "A1", controller_pins["GND"]).GetPosition(),
        1.5 if is_pyboard else 0.2,
        start_layers=(0, 1) if is_pyboard else (0,),
        step_mm=0.5 if is_pyboard else 0.25,
        clearance_mm=0.3 if is_pyboard else 0.2,
        via_diameter_mm=1.8 if is_pyboard else 0.8,
        via_drill_mm=0.9 if is_pyboard else 0.4,
    )
    ensure_connection(
        board,
        "FREQ",
        pad(board, "A1", controller_pins["FREQ"]).GetPosition(),
        pad(board, "J2", "11").GetPosition(),
        0.6 if is_pyboard else 0.5,
        via_diameter_mm=1.2 if is_pyboard else 0.8,
        via_drill_mm=0.6 if is_pyboard else 0.4,
    )
    if is_pyboard:
        for net_name, controller_pin, connector_ref, connector_pin in (
            ("SER", "25", "J2", "5"),
            ("SRCLK", "27", "J2", "6"),
            ("RCLK", "28", "J2", "7"),
            ("OE_N", "26", "J2", "8"),
            ("ENC_A", "1", "J3", "5"),
            ("ENC_B", "2", "J3", "6"),
            ("ENC_SW", "3", "J3", "7"),
            ("TUNE_SW", "4", "J3", "8"),
            ("BYPASS_SW", "5", "J3", "9"),
            ("FAULT_LED", "22", "J3", "10"),
            ("TUNE_LED", "21", "J3", "11"),
            ("RF_LED", "12", "J3", "12"),
            ("POWER_LED", "11", "J3", "13"),
            ("PTT_IN", "6", "J4", "1"),
            ("PTT_OUT", "7", "J4", "2"),
            ("INHIBIT", "8", "J4", "3"),
        ):
            ensure_connection(
                board,
                net_name,
                pad(board, "A1", controller_pin).GetPosition(),
                pad(board, connector_ref, connector_pin).GetPosition(),
                0.6,
                clearance_mm=0.21,
                via_diameter_mm=1.2,
                via_drill_mm=0.6,
            )
    for net_name, adc_pin, connector_pin in (
        ("FWD_V", "4", "9"),
        ("REV_V", "5", "10"),
        ("RF_TEMP", "7", "12"),
    ):
        adc_source = pad(board, "U1", adc_pin)
        escape_vias = [
            item
            for item in board.GetTracks()
            if isinstance(item, pcbnew.PCB_VIA)
            and item.GetNetname() == net_name
            and item.IsLocked()
            and pcbnew.ToMM(item.GetWidth(pcbnew.F_Cu)) <= (
                0.81 if is_pyboard else 0.61
            )
        ]
        if not is_pyboard and len(escape_vias) > 1:
            raise RuntimeError(
                f"expected at most one locked {net_name} escape via, got "
                f"{len(escape_vias)}"
            )
        start = (
            escape_via_position(board, net_name, adc_source)
            if is_pyboard
            else (
                escape_vias[0].GetPosition()
                if escape_vias
                else adc_source.GetPosition()
            )
        )
        ensure_connection(
            board,
            net_name,
            start,
            pad(board, "J2", connector_pin).GetPosition(),
            0.6 if is_pyboard else 0.2,
            start_layers=(0, 1) if escape_vias else (0,),
            step_mm=0.5 if is_pyboard else 0.25,
            clearance_mm=0.21 if is_pyboard else 0.2,
            via_diameter_mm=1.2 if is_pyboard else 0.8,
            via_drill_mm=0.6 if is_pyboard else 0.4,
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=("rf", "control", "control_pyboard"))
    parser.add_argument("board", type=Path)
    args = parser.parse_args()

    board_path = args.board.resolve()
    board = pcbnew.LoadBoard(str(board_path))
    if args.kind == "rf":
        complete_rf(board)
    else:
        complete_control(
            board,
            controller="pyboard" if args.kind == "control_pyboard" else "pico",
        )
    pcbnew.SaveBoard(str(board_path), board)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
