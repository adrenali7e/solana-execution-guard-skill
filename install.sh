#!/usr/bin/env bash
set -euo pipefail
DEST="${1:-$HOME/.claude/skills/solana-execution-guard}"
echo "Installing solana-execution-guard -> $DEST"
mkdir -p "$DEST"
cp -R skill/. "$DEST"/
echo "Done."
echo "Installed files:"
ls -R "$DEST"
echo ""
echo "The skill entry point is $DEST/SKILL.md"
