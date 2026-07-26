#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Loss-aware lumped model for the Rev A switched L network."""

from __future__ import annotations

import argparse
import cmath
import csv
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

Z0 = 50.0
L_STEPS_UH = (0.10, 0.22, 0.47, 1.0, 2.2, 4.7, 10.0)
C_STEPS_PF = (47.0, 100.0, 220.0, 470.0, 1000.0, 2200.0, 4700.0)


@dataclass(frozen=True)
class State:
    l_bits: int
    c_bits: int
    cap_on_antenna: bool

    @property
    def inductance_h(self) -> float:
        return sum(
            value * 1e-6
            for bit, value in enumerate(L_STEPS_UH)
            if self.l_bits & (1 << bit)
        )

    @property
    def capacitance_f(self) -> float:
        return sum(
            value * 1e-12
            for bit, value in enumerate(C_STEPS_PF)
            if self.c_bits & (1 << bit)
        )


@dataclass(frozen=True)
class Match:
    state: State
    input_impedance: complex
    swr: float


def parallel(a: complex, b: complex) -> complex:
    if abs(a) == 0 or abs(b) == 0:
        return 0j
    return 1.0 / (1.0 / a + 1.0 / b)


def input_impedance(
    load: complex,
    frequency_hz: float,
    state: State,
    inductor_q: float = 100.0,
    capacitor_q: float = 1000.0,
) -> complex:
    """Return the tuner input impedance, including first-order component loss."""
    omega = 2.0 * math.pi * frequency_hz
    inductance = state.inductance_h
    capacitance = state.capacitance_f

    x_l = omega * inductance
    z_l = complex(x_l / inductor_q if inductance else 0.0, x_l)

    if capacitance:
        susceptance = omega * capacitance
        # Capacitor loss is represented by a parallel conductance B/Q.
        y_c = complex(susceptance / capacitor_q, susceptance)
        z_c = 1.0 / y_c
    else:
        z_c = complex(float("inf"), 0.0)

    if state.cap_on_antenna:
        return z_l + parallel(load, z_c)
    return parallel(z_l + load, z_c)


def swr_from_impedance(impedance: complex, z0: float = Z0) -> float:
    denominator = impedance + z0
    if abs(denominator) < 1e-15:
        return float("inf")
    gamma = abs((impedance - z0) / denominator)
    gamma = min(gamma, 0.999999)
    return (1.0 + gamma) / (1.0 - gamma)


def best_match(
    load: complex,
    frequency_hz: float,
    states: Iterable[State] | None = None,
) -> Match:
    if states is None:
        states = (
            State(l_bits, c_bits, cap_side)
            for cap_side in (False, True)
            for l_bits in range(128)
            for c_bits in range(128)
        )

    best: Match | None = None
    for state in states:
        zin = input_impedance(load, frequency_hz, state)
        candidate = Match(state, zin, swr_from_impedance(zin))
        if best is None or candidate.swr < best.swr:
            best = candidate
    assert best is not None
    return best


def standard_loads() -> list[complex]:
    return [
        complex(10, 0),
        complex(25, 0),
        complex(50, 0),
        complex(100, 0),
        complex(250, 0),
        complex(10, 50),
        complex(10, -50),
        complex(25, 100),
        complex(25, -100),
        complex(100, 100),
        complex(100, -100),
        complex(250, 100),
        complex(250, -100),
    ]


def write_coverage(path: Path) -> int:
    frequencies = (1.8e6, 3.5e6, 7.1e6, 10.1e6, 14.2e6, 21.2e6, 28.5e6)
    path.parent.mkdir(parents=True, exist_ok=True)
    failures = 0
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(
            [
                "frequency_hz",
                "load_r_ohm",
                "load_x_ohm",
                "best_swr",
                "l_bits",
                "c_bits",
                "cap_side",
                "l_uH",
                "c_pF",
                "zin_r_ohm",
                "zin_x_ohm",
            ]
        )
        for frequency in frequencies:
            for load in standard_loads():
                match = best_match(load, frequency)
                if match.swr > 1.5:
                    failures += 1
                writer.writerow(
                    [
                        f"{frequency:.0f}",
                        f"{load.real:.3f}",
                        f"{load.imag:.3f}",
                        f"{match.swr:.5f}",
                        match.state.l_bits,
                        match.state.c_bits,
                        "antenna" if match.state.cap_on_antenna else "radio",
                        f"{match.state.inductance_h * 1e6:.3f}",
                        f"{match.state.capacitance_f * 1e12:.1f}",
                        f"{match.input_impedance.real:.3f}",
                        f"{match.input_impedance.imag:.3f}",
                    ]
                )
    return failures


def self_test() -> None:
    assert abs(sum(L_STEPS_UH) - 18.69) < 1e-9
    assert abs(sum(C_STEPS_PF) - 8737.0) < 1e-9
    bypass = State(0, 0, False)
    assert abs(input_impedance(50 + 0j, 14.2e6, bypass) - 50) < 1e-12
    assert abs(swr_from_impedance(50 + 0j) - 1.0) < 1e-12

    qualification_cases = [
        (7.1e6, complex(25, 50)),
        (14.2e6, complex(100, -100)),
        (28.5e6, complex(10, 50)),
    ]
    for frequency, load in qualification_cases:
        match = best_match(load, frequency)
        if match.swr > 1.5:
            raise AssertionError(
                f"coverage regression at {frequency:g} Hz, {load}: {match.swr:.3f}"
            )
    print("tuner model self-test passed")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--frequency", type=float, default=14.2e6)
    parser.add_argument("--load-r", type=float, default=50.0)
    parser.add_argument("--load-x", type=float, default=0.0)
    parser.add_argument("--coverage", type=Path)
    parser.add_argument("--self-test", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.self_test:
        self_test()
        return 0
    if args.coverage:
        failures = write_coverage(args.coverage)
        print(f"coverage report: {args.coverage} ({failures} cases above SWR 1.5)")
        return 0

    match = best_match(complex(args.load_r, args.load_x), args.frequency)
    print(
        f"SWR={match.swr:.4f} Zin={match.input_impedance.real:.2f}"
        f"{match.input_impedance.imag:+.2f}j ohm "
        f"L={match.state.inductance_h * 1e6:.3f} uH "
        f"C={match.state.capacitance_f * 1e12:.1f} pF "
        f"side={'ANT' if match.state.cap_on_antenna else 'RADIO'} "
        f"bits=L{match.state.l_bits:02x}/C{match.state.c_bits:02x}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
