#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Write stable SHA-256 manifests for the three fabrication packages."""

from __future__ import annotations

import hashlib
from pathlib import Path


def digest(path: Path) -> str:
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def main() -> int:
    project = Path(__file__).resolve().parents[1]
    fabrication = project / "hardware" / "fabrication"
    for board_name in ("rf", "control", "control-pyboard"):
        board_dir = fabrication / board_name
        manifest = board_dir / "SHA256SUMS"
        files = sorted(
            path
            for path in board_dir.rglob("*")
            if path.is_file() and path != manifest
        )
        lines = [
            f"{digest(path)}  {path.relative_to(board_dir).as_posix()}"
            for path in files
        ]
        manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"{board_name}: {len(files)} files -> {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
