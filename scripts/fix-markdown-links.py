#!/usr/bin/env python3
"""Retarget or unwrap broken relative markdown links in the public docs tree."""
from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")

# suffix of path -> replacement (relative to file being edited must be computed)
RETARGET_SUFFIX: dict[str, str] = {
    "decisions/2026-11-27-v0-design-locks.md": "design/v0-plus-design-paper.md",
    "decisions/2026-11-30-connect-only-payments.md": "design/v0-plus-design-paper.md",
    "decisions/2026-12-10-production-architecture.md": "architecture/production-compute-and-edge.md",
    "decisions/2026-12-02-runtime-deployment-ownership.md": "design/v0-plus-design-paper.md",
    "decisions/2026-11-25-hypermesh-connect-funds-flow.md": "design/v0-plus-design-paper.md",
    "payments.md": "public-bundle/payments.md",
    "models.md": "product/hardware-classes.md",
    "versioned-roadmap.md": "planning/versioned-roadmap.md",
    "roadmap.md": "planning/roadmap.md",
    "host-agent.md": "public-bundle/hosts.md",
    "host-enroll.md": "public-bundle/hosts.md",
    "voice.md": "design/v0-plus-design-paper.md",
    "vocabulary.md": "design/v0-plus-design-paper.md",
    "brand.md": "design/v0-plus-design-paper.md",
}


def existing_files() -> set[str]:
    out: set[str] = set()
    for p in ROOT.rglob("*.md"):
        if ".git" in p.parts:
            continue
        out.add(p.relative_to(ROOT).as_posix())
    return out


def resolve(from_file: str, target: str) -> str:
    base = os.path.dirname(from_file)
    return os.path.normpath(os.path.join(base, target)).replace("\\", "/")


def rel_path(from_file: str, repo_path: str) -> str:
    base = os.path.dirname(from_file)
    return os.path.relpath(ROOT / repo_path, ROOT / base).replace("\\", "/")


def retarget(from_file: str, target: str) -> str | None:
    plain = target.split("#", 1)[0]
    if plain.startswith("http") or plain.startswith("mailto:"):
        return None
    frag = ""
    if "#" in target:
        frag = "#" + target.split("#", 1)[1]
    if "decisions/" in plain or plain.startswith("decisions/"):
        return rel_path(from_file, "design/v0-plus-design-paper.md") + frag
    if plain == "payments.md":
        return rel_path(from_file, "public-bundle/payments.md") + frag
    if from_file.startswith("planning/") and plain.startswith("design/"):
        cand = plain
        if (ROOT / cand).is_file():
            return rel_path(from_file, cand) + frag
    if from_file.startswith("product/") and plain.startswith("design/"):
        cand = plain
        if (ROOT / cand).is_file():
            return rel_path(from_file, cand) + frag
    for suffix, repo_path in RETARGET_SUFFIX.items():
        if plain == suffix or plain.endswith("/" + suffix):
            return rel_path(from_file, repo_path) + frag
    return None


def process_file(path: Path, existing: set[str]) -> tuple[int, int]:
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(ROOT).as_posix()
    changed = 0
    stripped = 0

    def sub(m: re.Match[str]) -> str:
        nonlocal changed, stripped
        label, target = m.group(1), m.group(2).strip()
        if not target or target.startswith("http") or target.startswith("mailto:"):
            return m.group(0)
        new = retarget(rel, target)
        if new:
            changed += 1
            return f"[{label}]({new})"
        resolved = resolve(rel, target.split("#", 1)[0])
        if resolved in existing:
            return m.group(0)
        stripped += 1
        return label

    new_text = LINK.sub(sub, text)
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")
    return changed, stripped


def main() -> None:
    existing = existing_files()
    total_c, total_s = 0, 0
    for p in sorted(ROOT.rglob("*.md")):
        if ".git" in p.parts:
            continue
        c, s = process_file(p, existing)
        total_c += c
        total_s += s
    print(f"retargeted={total_c} stripped_to_plain_text={total_s}")


if __name__ == "__main__":
    main()