#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="${HOME}/.claude"

mkdir -p "${CLAUDE_DIR}/skills" "${CLAUDE_DIR}/commands"

rm -rf "${CLAUDE_DIR}/skills/tiktok-ai-video-studio"
cp -r "${ROOT_DIR}/.claude/skills/tiktok-ai-video-studio" "${CLAUDE_DIR}/skills/tiktok-ai-video-studio"
cp "${ROOT_DIR}/.claude/commands/make-video.md" "${CLAUDE_DIR}/commands/make-video.md"

echo "Installed Claude skill -> ${CLAUDE_DIR}/skills/tiktok-ai-video-studio"
echo "Installed slash command -> ${CLAUDE_DIR}/commands/make-video.md (/make-video)"
echo ""
echo "Next steps:"
echo "  1. Ensure ffmpeg, Node.js 20+, and Python 3.10+ are installed."
echo "  2. Run: python3 -m pip install edge-tts numpy scipy faster-whisper"
echo "  3. In Claude Code, run: /make-video <chủ đề video của bạn>"
