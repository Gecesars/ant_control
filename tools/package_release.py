#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Build review/manufacturing archives without modifying source artifacts."""

from __future__ import annotations

import hashlib
import subprocess
import zipfile
from pathlib import Path


def tracked_files(project: Path) -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=project,
        check=True,
        capture_output=True,
    )
    return [
        project / name.decode("utf-8")
        for name in result.stdout.split(b"\0")
        if name
    ]


def write_zip(output: Path, project: Path, files: list[Path]) -> None:
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            if path.is_file():
                archive.write(path, path.relative_to(project).as_posix())


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    project = Path(__file__).resolve().parents[1]
    output = project / "dist"
    output.mkdir(exist_ok=True)

    source_archive = output / "antenna-coupler-rev-a-source.zip"
    manufacturing_archive = output / "antenna-coupler-rev-a-manufacturing.zip"
    firmware_archive = output / "antenna-coupler-rev-a-bringup-firmware.zip"

    files = tracked_files(project)
    write_zip(source_archive, project, files)
    write_zip(
        manufacturing_archive,
        project,
        [
            path
            for path in files
            if path.is_relative_to(project / "hardware" / "fabrication")
            or path.is_relative_to(project / "mechanical")
            or path.is_relative_to(project / "docs" / "STM32F405RG")
            or path in {
                project / "docs" / "assembly.md",
                project / "docs" / "manufacturing.md",
                project / "docs" / "safety.md",
                project / "docs" / "test-plan.md",
                project / "hardware" / "bom" / "antenna-coupler-rev-a.csv",
                project
                / "hardware"
                / "bom"
                / "antenna-coupler-pyboard-v1.1.csv",
            }
        ],
    )

    uf2 = project / "build" / "pico" / "antenna_coupler.uf2"
    if not uf2.exists():
        raise SystemExit("missing UF2; run tools/build-firmware.sh first")
    write_zip(
        firmware_archive,
        project,
        [
            uf2,
            project / "docs" / "firmware.md",
            project / "docs" / "safety.md",
            *[
                path
                for path in files
                if path.is_relative_to(project / "firmware" / "pyboard")
                or path.is_relative_to(project / "docs" / "STM32F405RG")
            ],
        ],
    )

    manifest = output / "SHA256SUMS"
    archives = (source_archive, manufacturing_archive, firmware_archive)
    manifest.write_text(
        "".join(f"{sha256(path)}  {path.name}\n" for path in archives),
        encoding="utf-8",
    )
    for archive in archives:
        print(f"{archive.name}: {archive.stat().st_size} bytes")
    print(manifest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
