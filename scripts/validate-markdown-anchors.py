#!/usr/bin/env python3
"""Fail CI if a relative .md link uses a missing heading anchor."""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(([^)#]+\.md)(#[^)]+)\)")


def slugify(title: str) -> str:
    s = title.strip().lower()
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    s = re.sub(r"\s+", "-", s)
    return s


def headings(path: Path) -> set[str]:
    out: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(#{1,6})\s+(.+)", line)
        if m:
            out.add(slugify(m.group(2)))
    return out


def main() -> int:
    errors: list[str] = []
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        rel = md.relative_to(ROOT).as_posix()
        for m in LINK.finditer(md.read_text(encoding="utf-8")):
            target, frag = m.group(1), m.group(2)[1:]
            if target.startswith("http"):
                continue
            base = os.path.dirname(rel)
            resolved = Path(os.path.normpath(os.path.join(base, target)))
            if not (ROOT / resolved).is_file():
                continue
            if slugify(frag) not in headings(ROOT / resolved):
                errors.append(f"{rel}: {resolved}#{frag}")
    if errors:
        print("Missing heading anchors:", len(errors), file=sys.stderr)
        for e in errors:
            print(e, file=sys.stderr)
        return 1
    print("All markdown heading anchors resolve.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())