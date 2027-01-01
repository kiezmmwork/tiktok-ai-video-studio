#!/usr/bin/env bash
set -euo pipefail

# Cross-OS installer for VieNeu-TTS-Rust + Persistent Voice Bank (~/.tiktok-voice-bank)
# Usage:
#   bash scripts/setup_vieneu.sh              # installs v0.2.8 + q8 model (186 MB) + clone encoder
#   bash scripts/setup_vieneu.sh base         # installs base model (343 MB) + clone encoder

MODEL="${1:-${VIENEU_MODEL:-q8}}"
VERSION="${VIENEU_VERSION:-v0.2.8}"
VOICE_BANK_HOME="${VIENEU_HOME:-$HOME/.tiktok-voice-bank}"
BIN_DIR="$VOICE_BANK_HOME/bin"
BIN_PATH="$BIN_DIR/vieneu"

mkdir -p "$BIN_DIR" "$VOICE_BANK_HOME/models" "$VOICE_BANK_HOME/voices"

OS="$(uname -s | tr '[:upper:]' '[:lower:]')"
ARCH="$(uname -m)"

case "${OS}_${ARCH}" in
  linux_x86_64|linux_amd64)
    ASSET="vieneu-linux-x86_64.tar.gz"
    ;;
  linux_aarch64|linux_arm64)
    ASSET="vieneu-linux-arm64.tar.gz"
    ;;
  darwin_arm64|darwin_aarch64)
    ASSET="vieneu-macos-arm64.tar.gz"
    ;;
  darwin_x86_64)
    ASSET="vieneu-macos-x86_64.tar.gz"
    ;;
  *)
    echo "Unsupported OS/Arch: ${OS}_${ARCH}. Download manually from:"
    echo "https://github.com/vuisme/VieNeu-TTS-Rust/releases/tag/${VERSION}"
    exit 1
    ;;
esac

if [ ! -x "$BIN_PATH" ]; then
  URL="https://github.com/vuisme/VieNeu-TTS-Rust/releases/download/${VERSION}/${ASSET}"
  TMP_ARCHIVE="/tmp/${ASSET}"
  TMP_EXTRACT="/tmp/vieneu_extract_$$"
  echo "==> Downloading VieNeu-TTS-Rust (${VERSION} / ${ASSET})..."
  curl -fL --progress-bar "$URL" -o "$TMP_ARCHIVE"
  rm -rf "$TMP_EXTRACT" && mkdir -p "$TMP_EXTRACT"
  tar -xzf "$TMP_ARCHIVE" -C "$TMP_EXTRACT"
  FOUND_BIN="$(find "$TMP_EXTRACT" -type f -name 'vieneu' | head -n 1)"
  if [ -z "$FOUND_BIN" ]; then
    echo "ERROR: Could not locate 'vieneu' binary in ${ASSET}"
    exit 1
  fi
  cp "$FOUND_BIN" "$BIN_PATH"
  chmod +x "$BIN_PATH"
  # Copy any bundled default voices catalog JSON next to binary/home if present
  find "$TMP_EXTRACT" -maxdepth 3 -name "*.json" -exec cp -n {} "$VOICE_BANK_HOME/" \; 2>/dev/null || true
  rm -rf "$TMP_ARCHIVE" "$TMP_EXTRACT"
  echo "✓ Installed binary -> $BIN_PATH"
else
  echo "✓ VieNeu binary already installed -> $BIN_PATH"
fi

echo "==> Downloading VieNeu model '${MODEL}' + voice cloning encoder into ${VOICE_BANK_HOME}..."
VIENEU_HOME="$VOICE_BANK_HOME" "$BIN_PATH" download --model "$MODEL" --with-clone

echo ""
echo "==> Verifying installation:"
VIENEU_HOME="$VOICE_BANK_HOME" "$BIN_PATH" info
echo ""
echo "✓ VieNeu-TTS-Rust ready! Voice Bank home: ${VOICE_BANK_HOME}"
