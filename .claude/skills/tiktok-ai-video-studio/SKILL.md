---
name: tiktok-ai-video-studio
description: End-to-end automated production of vertical 9:16 (1080x1920) TikTok/Reels/Shorts tutorial and explainer videos using Remotion, offline 48kHz VieNeu-TTS-Rust (33 Vietnamese voices + reusable zero-shot voice cloning stored in a persistent Voice Bank), real user voiceover auto-sync via faster-whisper, Edge-TTS fallback, synthesized SFX/BGM, and an interactive HTML5 preview player. Trigger when the user asks to create a vertical short video, clone/save a reusable AI voice profile, pick male/female Vietnamese AI voices offline, or render TradingView/app/educational tutorials.
---

# TikTok AI Video Studio (Claude Edition — Offline 48 kHz Voice Bank Included)

Build publication-ready **9:16 (`1080×1920`, 30fps, H.264 MP4)** short-form videos automatically using **Remotion + VieNeu-TTS-Rust (Offline 48 kHz) + faster-whisper + FFmpeg**.

## Voice Engines & Persistent Voice Bank (`~/.tiktok-voice-bank/`)

1. **VieNeu-TTS-Rust (`provider: "vieneu-rust"`, DEFAULT — 100% Offline, Free Apache 2.0, Zero Cloud Blocking)**:
   - Single ~13–17 MB Rust binary + `q8` GGUF model (186 MB, 48 kHz, ~450 MB RAM, faster than real-time on CPU!).
   - **33 built-in Vietnamese voices across 3 regions** (21 North, 2 Central, 10 South — male & female; styles: `tu_nhien`, `tin_tuc`, `doc_truyen`) + built-in `sea_g2p` for numbers and Vietnamese–English mixed terms.
   - **Reusable Zero-Shot Voice Cloning**: Clone an authorized voice (user's own voice or licensed/consented speaker) from **3.5–5 seconds** of clean audio once via `scripts/voice_bank.py clone`. VieNeu saves a compact **~17 KB** profile (`~/.tiktok-voice-bank/voices/<id>.json`) with SECS similarity scoring (`>= 0.80` excellent, `0.70–0.79` good). Reuse it across unlimited videos via `--voice-profile <id>` without re-encoding or needing the original clip!
   - Portable backup/transfer between machines via `scripts/voice_bank.py export` / `import`.
   - **Never commit `~/.tiktok-voice-bank/voices/` to public Git repos** so personal cloned voices remain private.
2. **Real User Voice Auto-Sync (`provider: "custom-audio"`)**:
   - User records 1 continuous take (~35s, `.m4a`/`.mp3`/`.wav`/`.mp4`). FFmpeg studio-masters it and local `faster-whisper` + monotonic DP splits & syncs all scenes automatically.
3. **Edge-TTS Fallback (`provider: "edge-tts"`)**:
   - Automatic bidirectional fallback if VieNeu isn't installed yet, or for pure English scripts. If Edge-TTS fails/blocks, `build_audio.py` automatically falls back to offline `vieneu-rust`!

## Bundled Files

- `HUONG_DAN_SU_DUNG.md` — **Full Vietnamese user guide** (share with the user whenever they ask how to use this skill).
- `references/guided_intake.md` — **Proactive multiple-choice guided intake protocol** (including Voice Bank picker).
- `references/schema_and_scenes.md` — Full JSON schema and all 6 modular scene types (`tv_chart_pan`, `tv_indicator_search`, `tv_search_results`, `tv_indicator_settings`, `screenshot_spotlight`, `concept_cards`).
- `references/prompt_templates.md` — Copy-paste prompt templates and input checklist.
- `scripts/setup_vieneu.sh` — Cross-OS installer (macOS/Linux) for VieNeu-TTS-Rust binary + `q8` (186 MB) or `base` (343 MB) model + clone encoder into `~/.tiktok-voice-bank/`.
- `scripts/voice_bank.py` — Manage saved cloned voices & 33 preset voices (`list`, `suggest`, `clone`, `preview`, `delete`, `export`, `import`).
- `scripts/generate_sfx_and_bgm.py` — Procedural synthesizer for 7 copyright-free SFX + uplifting BGM loop.
- `scripts/align_real_voice.py` — FFmpeg studio mastering + `faster-whisper` alignment + monotonic DP scene splitter.
- `scripts/build_audio.py` — Unified audio builder (`vieneu-rust`, `custom-audio`, `edge-tts` with auto-fallback).
- `scripts/build_html_player.py` — Self-contained HTML5 video player (`out/<slug>_player.html`).
- `scripts/produce.sh` — Single-command end-to-end audio + Remotion render script.
- `assets/templates/` & `assets/remotion_template/` — Project templates and full Remotion source.

## Prerequisites & One-Time Setup

Check if `package.json` and `~/.tiktok-voice-bank/bin/vieneu` exist.
- If VieNeu offline voice engine is not yet installed:
  ```bash
  bash scripts/setup_vieneu.sh q8
  ```
- If running in a fresh folder without Remotion dependencies:
  ```bash
  python3 -m pip install -q edge-tts numpy scipy faster-whisper
  npm install --no-audit --no-fund
  python3 scripts/generate_sfx_and_bgm.py
  ```

## Step-by-Step Workflow

### 0. Proactive Guided Intake & Voice Picker (ASK FIRST!)
**NEVER guess the user's creative or voice choices when their request is brief.**
1. Read `references/guided_intake.md`.
2. If VieNeu is installed, run `python3 scripts/voice_bank.py suggest` so you can display the user's actual saved cloned voices alongside recommended male/female presets across North/Central/South!
3. Extract details already provided by the user (skip answered items; skip intake completely if they passed a ready `projects/<slug>.json` + voice flag).
4. In **1 compact turn**, ask ONLY missing choices via `AskUserQuestion` (or numbered A/B/C list with `(Khuyên dùng)` first): visual format, content angle + Open Loop sequel, audience/tone, **Voice Bank choice** (saved clone / 33 VieNeu presets / clone a new authorized voice / real recording), and asset/`@handle`.

### 1. Optional: Enroll & Save a New Reusable Cloned Voice
Whenever the user wants to clone & save a new voice (their own voice or an authorized/licensed voice sample):
```bash
python3 scripts/voice_bank.py clone \
  --ref /path/to/sample.m4a \
  --id giong_kenh_chinh \
  --name "Giọng Kênh Chính" \
  --start 0 --dur 4.5
```
Report the **SECS similarity score** (`>= 0.80` very close, `0.70–0.79` good, `< 0.65` recommend a cleaner 4s segment) and preview audio path (`~/.tiktok-voice-bank/voices/<id>_preview.wav`). Once saved, reuse it forever with `--voice-profile <id>`!

### 2. Write & Validate Project JSON (`projects/<slug>.json`)
Author `projects/<slug>.json` (target 100–165 Vietnamese words / 28–40s across 5–8 scenes, `highlightWords` on every scene, compliance `disclaimer` for finance) and run `python3 scripts/validate_script.py projects/<slug>.json` (0 errors, target >= 80/100).

### 3. Build Audio & Render 1080×1920 MP4
- **Offline VieNeu preset or saved cloned voice (DEFAULT — zero cloud blocks):**
  ```bash
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 --voice-profile <voice_id>
  ```
- **Real user 1-take recording (Whisper Auto-Sync):**
  ```bash
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 --voice /path/to/recording.m4a
  ```
- **Edge-TTS (e.g., pure English script):**
  ```bash
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 --provider edge-tts --voice-profile en-US-AndrewNeural
  ```

### 4. Generate Interactive HTML5 Preview Player & Deliver
```bash
python3 scripts/build_html_player.py out/<slug>.mp4 src/generated/active-project.json out/<slug>_player.html
```
Report the full HD MP4 path (`out/<slug>.mp4`), HTML5 player path (`out/<slug>_player.html`), total duration, and voice profile used.
