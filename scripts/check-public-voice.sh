#!/usr/bin/env bash
# Fail if committed files use internal agent-ops language (case-insensitive).
# Product Greenlight and Product Sign-off are the product review names and are allowed.
# Soft Soft and Hard OK stay banned.
set -euo pipefail
cd "$(dirname "$0")/.."
pattern='Research Bot|Developer Bot|Product Developer|Soft Soft|Hard OK|Fast-Grok|Ready-to-Paste|Cursor Composer|If you are an AI|chris@192\.168\.6\.50|Chris/Product lock|Do not amend|Do not invent|ATAK|tennesseewindage\.com|Tennessee Windage|Light ?Fight|LightIFF|Owner: Chris|Chris lock'
matches="$(git grep -niE "$pattern" -- \
  ':!scripts/check-public-voice.sh' \
  ':!scripts/validate-roadmap.py' \
  || true)"
if [ -n "$matches" ]; then
  printf '%s\n' "$matches"
  echo "Public voice check failed. Write for a person. Do not name internal agents, people, or decision codenames." >&2
  exit 1
fi
echo "Public voice check passed."
