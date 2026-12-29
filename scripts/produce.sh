#!/usr/bin/env bash
set -euo pipefail

PROJECT_JSON="${1:-projects/ut-bot-demo.json}"
OUT_MP4="${2:-out/ut-bot-demo.mp4}"
VOICE_FILE="${3:-}"

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [ ! -f "public/audio/bgm_inspire.wav" ]; then
  echo "==> Generating SFX and BGM assets..."
  python3 scripts/generate_sfx_and_bgm.py
fi

if [ -n "$VOICE_FILE" ]; then
  echo "==> Syncing REAL voice recording ($VOICE_FILE) with Whisper word alignment..."
  python3 scripts/build_audio.py "$PROJECT_JSON" --voice "$VOICE_FILE"
else
  echo "==> Synthesizing Vietnamese TTS voiceover & subtitle timestamps..."
  python3 scripts/build_audio.py "$PROJECT_JSON"
fi

echo "==> Rendering 1080x1920 MP4 via Remotion..."
mkdir -p "$(dirname "$OUT_MP4")"
npx remotion render src/index.ts TikTokTutorial "$OUT_MP4" --concurrency=4

echo "==> Finished! Video saved to: $ROOT_DIR/$OUT_MP4"
