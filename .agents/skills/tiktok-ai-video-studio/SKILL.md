---
name: tiktok-ai-video-studio
description: End-to-end automated production of vertical 9:16 (1080x1920) TikTok/Reels/Shorts tutorial and explainer videos using Remotion, offline 48kHz VieNeu-TTS-Rust (33 Vietnamese voices + reusable zero-shot voice cloning stored in a persistent Voice Bank), real user voiceover auto-sync via faster-whisper, Edge-TTS fallback, synthesized SFX/BGM, and an interactive HTML5 preview player. Use when the user asks to create an automated vertical video, clone/save a reusable AI voice profile, pick male/female Vietnamese AI voices offline, or render TradingView/app/educational tutorials.
---

# TikTok AI Video Studio Skill (Offline 48 kHz Voice Bank Included)

Produces publication-ready **9:16 (`1080×1920`, 30fps, H.264 MP4)** short-form videos completely automatically inside Antigravity — powered by **VieNeu-TTS-Rust (100% offline 48 kHz, 33 Vietnamese voices across 3 regions + reusable 3.5–5s zero-shot voice cloning saved in `~/.tiktok-voice-bank/voices/<id>.json`)**, real user voiceover auto-sync via `faster-whisper`, and automatic fallback to `edge-tts`.

## Bundled Resources

Before running, fetch needed bundled files via `get_skill_resources` (or inspect them directly if workspace `/home/antigravity/ai-video-studio` already exists):
- `HUONG_DAN_SU_DUNG.md` — **Full Vietnamese user guide** (workflow, Voice Bank & cloning guide, guided intake, input checklist, prompt templates).
- `references/guided_intake.md` — **Proactive multiple-choice guided intake protocol** (including Voice Bank picker).
- `references/schema_and_scenes.md` — Full JSON schema and all 6 modular scene types (`tv_chart_pan`, `tv_indicator_search`, `tv_search_results`, `tv_indicator_settings`, `screenshot_spotlight`, `concept_cards`).
- `references/prompt_templates.md` — Ready-to-use prompt templates and input specs.
- `scripts/setup_vieneu.sh` — Cross-OS installer downloading VieNeu-TTS-Rust binary (~13–17 MB) + `q8` GGUF model (186 MB, 48 kHz) + clone encoder into `~/.tiktok-voice-bank/`.
- `scripts/voice_bank.py` — Persistent Voice Bank CLI (`list`, `suggest`, `clone`, `preview`, `delete`, `export`, `import`).
- `scripts/generate_sfx_and_bgm.py` — Synthesizes 7 copyright-free SFX (`whoosh`, `pop`, `confetti`, `typing`, `alert`, `impact`, `click`) + inspirational BGM loop.
- `scripts/align_real_voice.py` — Masters real voice recordings and aligns spoken words to multi-scene boundaries via local `faster-whisper` + monotonic DP.
- `scripts/build_audio.py` — Unified audio builder (`vieneu-rust` default offline, `custom-audio`, `edge-tts` fallback) outputting `src/generated/active-project.json`.
- `scripts/build_html_player.py` — Wraps the rendered MP4 into a self-contained HTML5 video player with chapter jumps and 1-click MP4 download.
- `scripts/produce.sh` — Single-command end-to-end build + render runner.
- `assets/templates/` & `assets/remotion_template/` — Reference JSONs and complete Remotion React source.

## Step 0: Proactive Guided Intake & Voice Picker (Chủ Động Hỏi Gợi Ý Chọn Nhanh)

**NEVER guess missing creative or voice choices when the user gives a short prompt.**
1. Read `references/guided_intake.md` and run `python3 scripts/voice_bank.py suggest` (if VieNeu is installed) to show saved cloned voices + recommended 3-region male/female presets.
2. Extract everything the user ALREADY specified (skip already-answered items).
3. If key parameters (visual format, content angle & Open Loop sequel, audience/tone, **Voice Bank choice**, `@handle`/asset) are missing, **proactively ask them in 1 single turn via `ask_question`** with `(Recommended)` on the first option.
4. Wait for the user's selections, then proceed cleanly through Steps 1–4.

## Step 1: Bootstrap Workspace & Offline Voice Bank (Skip if already installed)
- If `/home/antigravity/ai-video-studio/package.json` is missing, install `ffmpeg`, `edge-tts`, `numpy`, `scipy`, `faster-whisper`, Remotion npm packages, copy bundled `assets/remotion_template/*` and `scripts/*`, and run `python3 scripts/generate_sfx_and_bgm.py`.
- If `~/.tiktok-voice-bank/bin/vieneu` is missing, install offline 48 kHz VieNeu-TTS-Rust + `q8` model + clone encoder in ~10 seconds:
  ```bash
  bash /home/antigravity/ai-video-studio/scripts/setup_vieneu.sh q8
  ```

## Step 2: Optional — Clone & Save a Reusable Voice Profile
When the user uploads a 3.5–5s+ voice clip (their own voice or an authorized/licensed speaker) to save permanently for reuse:
```bash
cd /home/antigravity/ai-video-studio
python3 scripts/voice_bank.py clone --ref /home/antigravity/upload/<sample> --id <voice_id> --name "<Display Name>" --start 0 --dur 4.5
```
Check the **SECS score** (`>= 0.80` very close, `0.70–0.79` good, `< 0.65` suggest a cleaner 4s segment) and let the user listen to `~/.tiktok-voice-bank/voices/<voice_id>_preview.wav` (or inspect with `view_file`). Once enrolled, `<voice_id>.json` (~17 KB) can be reused indefinitely via `--voice-profile <voice_id>` and exported across devices with `voice_bank.py export`.

## Step 3: Author `projects/<slug>.json`, Build Audio & Render 1080×1920 MP4
- **Offline VieNeu preset or saved cloned voice (DEFAULT):**
  ```bash
  cd /home/antigravity/ai-video-studio
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 --voice-profile <voice_id>
  ```
- **Real User 1-Take Recording (Whisper Auto-Sync):**
  ```bash
  cd /home/antigravity/ai-video-studio
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 --voice /home/antigravity/upload/<recording>
  ```

## Step 4: Verify Quality & Deliver HTML5 Player Artifact
1. Inspect the rendered MP4 directly with `view_file` (`/home/antigravity/ai-video-studio/out/<slug>.mp4`).
2. **Always deliver an interactive HTML5 Video Player artifact** (Markdown `![](file.mp4)` does NOT play video):
   - Create `<Artifact Directory Path>/<slug>_player.html` via `write_to_file` (`ArtifactMetadata: { UserFacing: true, RequestFeedback: false }`), then run:
     ```bash
     python3 /home/antigravity/ai-video-studio/scripts/build_html_player.py \
       /home/antigravity/ai-video-studio/out/<slug>.mp4 \
       /home/antigravity/ai-video-studio/src/generated/active-project.json \
       "<Artifact Directory Path>/<slug>_player.html"
     ```
3. Point the user to the HTML5 player artifact and the HD MP4 file path.
