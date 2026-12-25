#!/usr/bin/env bash
# sync-skill-content.sh — populate skills/*/SKILL.md with full v2.1 inline content
#                        from the bundled docs/full-skills/ canonical sources.
#
# This repo does not ship docs/full-skills/: the SKILL.md files under skills/ already
# hold the full content, so running this after a clone changes nothing. It is only
# useful to maintainers who keep separate full sources in docs/full-skills/.
#
# Usage:
#   ./scripts/recon/sync-skill-content.sh             # interactive, prompts before overwrite
#   ./scripts/recon/sync-skill-content.sh --force     # non-interactive overwrite
#   ./scripts/recon/sync-skill-content.sh --check     # verify checksums; no changes

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

# Mapping: full-skills source → SKILL.md destination
SKILLS=(
  "osint-methodology"
  "offensive-osint"
)

FORCE=false
CHECK_ONLY=false
CHECK_FAILED=false

for arg in "$@"; do
  case "$arg" in
    --force|-f) FORCE=true ;;
    --check|-c) CHECK_ONLY=true ;;
    --help|-h)
      grep '^#' "$0" | sed 's/^# \?//'
      exit 0
      ;;
    *)
      echo "Unknown argument: $arg" >&2
      echo "Run with --help for usage." >&2
      exit 2
      ;;
  esac
done

echo "==> Syncing SKILL.md content from docs/full-skills/"

for skill in "${SKILLS[@]}"; do
  SRC="$REPO_ROOT/docs/full-skills/$skill.SKILL.full.md"
  DST="$REPO_ROOT/skills/$skill/SKILL.md"

  if [ ! -f "$SRC" ]; then
    echo "  ⚠  Source missing: $SRC"
    echo "      (Skipping. skills/$skill/SKILL.md already holds the full content.)"
    continue
  fi

  if [ "$CHECK_ONLY" = true ]; then
    SRC_HASH=$(sha256sum "$SRC" | awk '{print $1}')
    if [ -f "$DST" ]; then
      DST_HASH=$(sha256sum "$DST" | awk '{print $1}')
      if [ "$SRC_HASH" = "$DST_HASH" ]; then
        echo "  ✓  $skill: in sync"
      else
        echo "  ✗  $skill: DRIFT (run without --check to update)"
        CHECK_FAILED=true
      fi
    else
      echo "  ✗  $skill: destination missing (run without --check to populate)"
      CHECK_FAILED=true
    fi
    continue
  fi

  if [ -f "$DST" ] && [ "$FORCE" = false ]; then
    echo
    echo "  $skill: existing SKILL.md will be overwritten with full v2.1 content."
    read -p "  Continue? [y/N] " -n 1 -r REPLY
    echo
    if [[ ! "$REPLY" =~ ^[Yy]$ ]]; then
      echo "  Skipping $skill."
      continue
    fi
  fi

  cp "$SRC" "$DST"
  LINES=$(wc -l < "$DST")
  BYTES=$(wc -c < "$DST")
  echo "  ✓  $skill: $LINES lines, $BYTES bytes installed at $DST"
done

if [ "$CHECK_ONLY" = true ] && [ "$CHECK_FAILED" = true ]; then
  exit 1
fi

if [ "$CHECK_ONLY" = false ]; then
  echo
  echo "==> Done. Skills are ready to load."
  echo "    Verify: head -5 skills/*/SKILL.md"
  echo "    Install: see docs/recon/installation.md"
fi
