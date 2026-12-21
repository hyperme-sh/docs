#!/usr/bin/env python3
"""Validate planning/roadmap.md structure and cell constraints."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROADMAP = ROOT / "planning" / "roadmap.md"

REQUIRED_COLUMNS = ["Feature ID", "Horizon", "Feature", "Status", "Owning Repo", "Link"]
HORIZONS = {"v0", "pre-v1", "v1", "post-v1"}
STATUSES = {"planned", "in-progress", "shipped", "parked"}
FEATURE_ID = re.compile(r"^[A-Z]{2,5}-\d{3}$")
_DATE_IN_TEXT = r"\b20\d{2}-\d{2}\b"
_INTERNAL_TERMS = (
    r"\block\b|frozen|Codex|Soft Soft|Greenlight|Sign-off|hypermesh-docs"
)
_MARKUP = r"```|^\s*[-*]\s"
FORBIDDEN_IN_PROSE = re.compile(
    rf"({_INTERNAL_TERMS}|{_DATE_IN_TEXT}|{_MARKUP})",
    re.IGNORECASE | re.MULTILINE,
)
FORBIDDEN_IN_FEATURE = re.compile(
    rf"({_INTERNAL_TERMS}|{_DATE_IN_TEXT}|#\d+|{_MARKUP})",
    re.IGNORECASE | re.MULTILINE,
)
TABLE_ROW = re.compile(r"^\|(.+)\|\s*$")


def main() -> int:
    if not ROADMAP.is_file():
        print(f"Missing {ROADMAP}", file=sys.stderr)
        return 1

    lines = ROADMAP.read_text(encoding="utf-8").splitlines()
    non_table: list[str] = []
    in_table = False
    table_lines: list[str] = []

    for line in lines:
        stripped = line.strip()
        if TABLE_ROW.match(stripped):
            in_table = True
            table_lines.append(stripped)
        else:
            in_table = False
            if stripped:
                non_table.append(stripped)

    errors: list[str] = []
    for prose in non_table:
        if FORBIDDEN_IN_PROSE.search(prose):
            errors.append(f"Intro line contains disallowed internal terms or markup: {prose!r}")

    if len(non_table) > 20:
        print(
            f"Too much non-table prose: {len(non_table)} non-empty lines (max 20).",
            file=sys.stderr,
        )
        for line in non_table[:5]:
            print(f"  {line}", file=sys.stderr)
        return 1

    if len(table_lines) < 2:
        print("roadmap.md must include at least one Markdown table.", file=sys.stderr)
        return 1

    header_cells = [c.strip() for c in table_lines[0].strip("|").split("|")]
    if header_cells != REQUIRED_COLUMNS:
        print("Table header must be exactly:", file=sys.stderr)
        print("| " + " | ".join(REQUIRED_COLUMNS) + " |", file=sys.stderr)
        print("Found:", header_cells, file=sys.stderr)
        return 1

    seen_ids: dict[str, int] = {}
    data_rows = [r for r in table_lines[2:] if not re.match(r"^\|[-:\s|]+\|$", r)]

    for row in data_rows:
        cells = [c.strip() for c in row.strip("|").split("|")]
        if len(cells) != len(REQUIRED_COLUMNS):
            errors.append(f"Row has {len(cells)} columns, expected {len(REQUIRED_COLUMNS)}: {row}")
            continue
        fid, horizon, feature, status, repo, link = cells

        if not FEATURE_ID.match(fid):
            errors.append(f"{fid}: Feature ID must match ^[A-Z]{{2,5}}-[0-9]{{3}}$")
        elif fid in seen_ids:
            errors.append(f"{fid}: duplicate Feature ID")
        else:
            seen_ids[fid] = 1

        if horizon not in HORIZONS:
            errors.append(f"{fid}: Horizon must be one of {sorted(HORIZONS)}, got {horizon!r}")

        if status not in STATUSES:
            errors.append(f"{fid}: Status must be one of {sorted(STATUSES)}, got {status!r}")

        if "\n" in feature or len(feature) > 140:
            errors.append(f"{fid}: Feature must be a single line of at most 140 characters")
        if FORBIDDEN_IN_FEATURE.search(feature):
            errors.append(f"{fid}: Feature contains disallowed internal terms or markup: {feature!r}")

        if not repo:
            errors.append(f"{fid}: Owning Repo is required")

    if errors:
        print("Roadmap validation failed:", file=sys.stderr)
        for e in errors:
            print(e, file=sys.stderr)
        return 1

    print(f"Roadmap validation passed ({len(data_rows)} features, {len(non_table)} intro lines).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())