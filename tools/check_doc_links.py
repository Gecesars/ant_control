#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Validate relative Markdown links without requiring network access."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote


LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    failures: list[str] = []
    for document in sorted(root.rglob("*.md")):
        if any(part in {".git", "build", "dist"} for part in document.parts):
            continue
        text = document.read_text(encoding="utf-8")
        for line_number, line in enumerate(text.splitlines(), start=1):
            for raw_target in LINK.findall(line):
                target = raw_target.strip().split(maxsplit=1)[0].strip("<>")
                if (
                    not target
                    or target.startswith(("#", "http://", "https://", "mailto:"))
                ):
                    continue
                path_text = unquote(target.split("#", 1)[0])
                candidate = (document.parent / path_text).resolve()
                if not candidate.exists():
                    failures.append(
                        f"{document.relative_to(root)}:{line_number}: "
                        f"missing {target}"
                    )
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print("Markdown relative links: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
