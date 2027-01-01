---
name: tiktok-ai-video-studio
description: End-to-end automated production of vertical 9:16 (1080x1920) TikTok/Reels/Shorts tutorial and explainer videos using Remotion, free Vietnamese Edge-TTS or real user voiceover auto-synced via faster-whisper, synthesized SFX/BGM, and an interactive HTML5 preview player. Trigger when the user asks to create an automated vertical short video, TradingView/indicator mobile tutorial, app walkthrough with screenshots, or educational motion-graphics video.
---

# TikTok AI Video Studio (Claude Edition)

Build publication-ready **9:16 (`1080×1920`, 30fps, H.264 MP4)** short-form videos automatically using **Remotion + Python (`edge-tts` / `faster-whisper`) + FFmpeg**.

Supports two voice modes:
1. **Real User Voice Auto-Sync (Recommended for personal branding)**: User records **1 continuous take (~35s)** on their phone (`.m4a`, `.mp3`, `.wav`, `.ogg`, or `.mp4`). The pipeline applies FFmpeg studio mastering (`highpass`, `afftdn`, `acompressor`, `loudnorm`), runs local `faster-whisper` (`small`, int8 CPU) with script prompt hinting, splits the recording cleanly across all scenes via monotonic DP, rescales visual cues safely, and renders synced captions.
2. **Free AI Voice (`edge-tts`)**: Vietnamese neural voices (`vi-VN-HoaiMyNeural` female North, `vi-VN-NamMinhNeural` male) with automatic dead-air trimming, FFmpeg `atempo` speedup, Vietnamese phonetic overrides for English trading terms, and phrase-preserving subtitle chunking.

## Bundled Files

- `HUONG_DAN_SU_DUNG.md` — **Full Vietnamese user guide** (workflow, guided intake, input checklist, prompt templates, and CLI commands — share with the user whenever they ask how to use this skill).
- `references/guided_intake.md` — **Proactive multiple-choice guided intake protocol** (read this first whenever user request is brief or missing parameters!).
- `references/schema_and_scenes.md` — Full JSON schema and all 6 modular scene types (`tv_chart_pan`, `tv_indicator_search`, `tv_search_results`, `tv_indicator_settings`, `screenshot_spotlight`, `concept_cards`).
- `references/prompt_templates.md` — Copy-paste prompt templates and input checklist.
- `scripts/generate_sfx_and_bgm.py` — Procedural synthesizer for 7 copyright-free SFX (`whoosh`, `pop`, `confetti`, `typing`, `alert`, `impact`, `click`) + uplifting BGM loop.
- `scripts/align_real_voice.py` — FFmpeg studio mastering + `faster-whisper` word alignment + monotonic DP scene splitter.
- `scripts/build_audio.py` — Edge-TTS and real-voice pipeline outputting `src/generated/active-project.json`.
- `scripts/build_html_player.py` — Builds a self-contained HTML5 player (`out/<slug>_player.html`) with chapter jump buttons and 1-click MP4 download.
- `scripts/produce.sh` — Single-command end-to-end audio + Remotion render script.
- `assets/templates/` — Reference JSONs (`ut-bot-demo.json`, `general-tips-template.json`).
- `assets/remotion_template/` — Complete Remotion TypeScript/React source for bootstrapping a fresh workspace.

## Prerequisites & Workspace Check

Before generating a video, check if the current directory (or `./ai-video-studio`) already has `package.json` and `scripts/produce.sh`.

If running in a brand-new folder without the studio files:
1. Ensure **Node.js >= 20**, **Python >= 3.10**, and **FFmpeg** (`brew install ffmpeg` on macOS, `sudo apt-get install -y ffmpeg` on Ubuntu/Debian) are available.
2. Install Python dependencies:
   ```bash
   python3 -m pip install -q edge-tts numpy scipy faster-whisper
   ```
3. Bootstrap the Remotion workspace by copying `assets/remotion_template/*` and `scripts/*` from this skill directory into the workspace, then run:
   ```bash
   npm install --no-audit --no-fund remotion @remotion/cli @remotion/transitions @remotion/google-fonts react react-dom zod lucide-react
   npm install --no-audit --no-fund -D typescript @types/react tsx
   python3 scripts/generate_sfx_and_bgm.py
   ```

## Step-by-Step Workflow

### 0. Proactive Guided Intake (ASK FIRST With Multiple-Choice Options!)
**NEVER guess the user's creative direction when their request is brief or underspecified.**
Before writing `projects/<slug>.json` or rendering:
1. Read `references/guided_intake.md`.
2. Extract whatever the user ALREADY stated (skip already-answered items!).
3. If the user passed a ready `projects/<slug>.json` path + voice option, skip intake and go straight to Step 3.
4. Otherwise, **proactively ask the missing choices in 1 compact turn as multiple-choice suggestions** (use `AskUserQuestion` in Claude Code when available, or a crisp numbered A/B/C menu with `(Khuyên dùng)` marked first so the user can reply e.g. `1A, 2A, 3B, @handle`):
   - **Visual format** (`TradingView vector` / `Ảnh chụp app thật` / `Thẻ kiến thức concept_cards` / `Kết hợp`)
   - **Content angle & Open Loop sequel** (tailor 3 concrete suggestions directly to their topic!)
   - **Audience & tone** (`Người mới 35s` / `Chuyên sâu kỹ thuật` / `Cảnh báo sai lầm`)
   - **Voice mode** (`Giọng thu âm thật 1 lượt` / `Edge-TTS nữ miễn phí` / `Edge-TTS nam miễn phí`)
   - **Asset/Symbol, `@handle` CTA & Compliance disclaimer**
5. Wait for the user's selections, then proceed immediately to Step 1–4.

### 1. Lock Confirmed Inputs
Using the user's answers (or defaults if they replied `"Mặc định"`), finalize:
- **Topic & format**: TradingView indicator tutorial (symbol, timeframe, search query, exact author name, settings inputs) OR app tutorial with real screenshots (`screenshot_spotlight`) OR educational tips/checklist (`concept_cards`).
- **Channel handle (`@handle`)** and **Next Episode Teaser** for the Open-Loop End Card (`VIDEO SAU`).
- **Voice mode**: Real voice recording OR Edge-TTS (`vi-VN-HoaiMyNeural` / `vi-VN-NamMinhNeural`).

### 2. Write Project JSON (`projects/<slug>.json`)
Read `references/schema_and_scenes.md` first, then author `projects/<slug>.json`:
- Target **90–115 Vietnamese words (~30–40 seconds)** across 5–8 punchy scenes.
- Structure: **Hook** (`hookTitleStyle: true` + confetti badge) → **Steps 1..N** (`whip_left` transitions + `whoosh` SFX + spotlight/zoom/modal) → **Mid-video Pattern Interrupt** (warning with `alert` SFX) → **Warning/Twist + Open Loop End Card** (`mood: "warning"`, compliance `disclaimer`, `impact` flash/shake, `endCard` + `confetti`).
- Populate `highlightWords` on every scene (2–4 key terms) so subtitles highlight them in gold without splitting Vietnamese compound words.
- If using `screenshot_spotlight`, copy user screenshots to `public/images/<file>` and reference `"images/<file>"`.

> **Important for Real Voice Mode:** If the user asked to use their real voice and has NOT provided an audio file yet, save `projects/<slug>.json`, present the numbered narration lines cleanly so they can record 1 continuous take (~35s), and **wait** for their audio file path before Step 3.

### 3. Build Audio & Render 1080×1920 MP4
- **With Edge-TTS (AI voice):**
  ```bash
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4
  ```
- **With Real User Voice (1-take recording):**
  ```bash
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 /path/to/user_recording.m4a
  ```

### 4. Generate Interactive HTML5 Preview Player & Verify
Build a self-contained HTML5 player for instant playback and chapter inspection:
```bash
python3 scripts/build_html_player.py out/<slug>.mp4 src/generated/active-project.json out/<slug>_player.html
```
Verify the render succeeded (`ls -lh out/<slug>.mp4 out/<slug>_player.html`) and inspect key frames if needed (`ffmpeg -ss <sec> -i out/<slug>.mp4 -frames:v 1 /tmp/check.png`).

Finally, tell the user:
- Full HD MP4 output path: `out/<slug>.mp4` (`1080×1920`, 30fps, H.264)
- Interactive HTML5 preview player path: `out/<slug>_player.html` (open in any browser to watch with audio and jump between chapters)
- Total duration and any suggested tweaks (voice speed, English phonetic overrides in `VI_TTS_PHONETICS`, or visual timing).
