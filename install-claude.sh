#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="${HOME}/.claude"

mkdir -p "${CLAUDE_DIR}/skills" "${CLAUDE_DIR}/commands" "${CLAUDE_DIR}/agents"

for skill in tiktok-script-research tiktok-ai-video-studio; do
  rm -rf "${CLAUDE_DIR}/skills/${skill}"
  cp -r "${ROOT_DIR}/.claude/skills/${skill}" "${CLAUDE_DIR}/skills/${skill}"
  echo "Installed Claude skill -> ${CLAUDE_DIR}/skills/${skill}"
done

for cmd in research-script.md make-video.md; do
  cp "${ROOT_DIR}/.claude/commands/${cmd}" "${CLAUDE_DIR}/commands/${cmd}"
  echo "Installed slash command -> ${CLAUDE_DIR}/commands/${cmd}"
done

cp "${ROOT_DIR}/.claude/agents/tiktok-quality-reviewer.md" "${CLAUDE_DIR}/agents/tiktok-quality-reviewer.md"
echo "Installed Independent Reviewer Subagent -> ${CLAUDE_DIR}/agents/tiktok-quality-reviewer.md"

echo ""
echo "Next steps:"
echo "  1. Ensure ffmpeg, Node.js 20+, and Python 3.10+ are installed."
echo "  2. Run: python3 -m pip install edge-tts numpy scipy faster-whisper yt-dlp"
echo "  3. Install Offline 48kHz Voice Engine + Voice Cloning (186 MB Q8):"
echo "     bash scripts/setup_vieneu.sh q8"
echo "  4. In Claude Code:"
echo "     - Stage 0 (Research & Script): /research-script <chủ đề hoặc link TikTok>"
echo "     - Stage 1-5 (Render Video):    /make-video projects/<slug>.json [--voice-profile <id> | --voice recording.m4a]"
