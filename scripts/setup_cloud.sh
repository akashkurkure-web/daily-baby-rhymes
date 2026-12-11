#!/usr/bin/env bash
# One-time setup for a Claude Code cloud environment (or any Ubuntu box).
# Usage: bash scripts/setup_cloud.sh [--dry-run]
set -euo pipefail
DRY=${1:-}
run() { echo "+ $*"; [ "$DRY" = "--dry-run" ] || "$@"; }

command -v ffmpeg >/dev/null || run sudo apt-get update -y
command -v ffmpeg >/dev/null || run sudo apt-get install -y ffmpeg
command -v node >/dev/null || { echo "Node.js 18+ is required"; exit 1; }
command -v python3 >/dev/null || { echo "Python 3.10+ is required"; exit 1; }

# ffmpeg-skill (MIT, pinned). Installs the skill into ~/.claude/skills/ffmpeg-skill for .mcp.json.
run npx -y ffmpeg-skill@4.40.16
# Python client for fal.ai
run python3 -m pip install --quiet "fal-client>=0.5"
# Remotion deps (once remotion/package.json exists, Step 2)
[ -f remotion/package.json ] && run npm --prefix remotion ci || echo "remotion/ not initialised yet (Step 2)"

[ -n "${FAL_KEY:-}" ] && echo "FAL_KEY set" || echo "WARNING: FAL_KEY not set"
ffmpeg -version | head -1
