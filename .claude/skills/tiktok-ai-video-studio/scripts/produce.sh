#!/usr/bin/env bash
set -euo pipefail

# End-to-end automated video producer:
#   bash scripts/produce.sh projects/ut-bot-demo.json out/ut-bot.mp4
#   bash scripts/produce.sh projects/ut-bot-demo.json out/ut-bot.mp4 --voice-profile giong_kenh
#   bash scripts/produce.sh projects/ut-bot-demo.json out/ut-bot.mp4 --voice /path/to/recording.m4a
#   bash scripts/produce.sh projects/ut-bot-demo.json out/ut-bot.mp4 /path/to/recording.m4a

PROJECT_JSON="${1:-projects/ut-bot-demo.json}"
OUT_MP4="${2:-out/ut-bot-demo.mp4}"
shift 2 || true

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [ ! -f "public/audio/bgm_inspire.wav" ]; then
  echo "==> Generating SFX and BGM assets..."
  python3 scripts/generate_sfx_and_bgm.py
fi

AUDIO_ARGS=()
if [ $# -ge 1 ]; then
  if [[ "$1" == --* ]]; then
    AUDIO_ARGS=("$@")
  else
    # Backwards-compatible positional 3rd argument for real voice recording file
    AUDIO_ARGS=("--voice" "$1")
  fi
fi

echo "==> Building audio & synchronized subtitles..."
python3 scripts/build_audio.py "$PROJECT_JSON" "${AUDIO_ARGS[@]}"

echo "==> Rendering 1080x1920 MP4 via Remotion..."
mkdir -p "$(dirname "$OUT_MP4")"
npx remotion render src/index.ts TikTokTutorial "$OUT_MP4" --concurrency=4

echo "==> Finished! Video saved to: $ROOT_DIR/$OUT_MP4"
