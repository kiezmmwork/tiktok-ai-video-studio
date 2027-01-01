---
name: tiktok-ai-video-studio
description: End-to-end automated production of vertical 9:16 (1080x1920) TikTok/Reels/Shorts tutorial and explainer videos using Remotion, Vietnamese Edge-TTS or real user voiceover auto-synced via faster-whisper, synthesized SFX/BGM, and an interactive HTML5 preview player. Use when the user asks to create an automated vertical video, TradingView/indicator mobile tutorial, app walkthrough with screenshots, or educational motion-graphics short video.
---

# TikTok AI Video Studio Skill

Produces publication-ready **9:16 (`1080×1920`, 30fps, H.264 MP4)** short-form videos completely automatically inside Antigravity — supporting both **free Vietnamese Edge-TTS** and **real user voiceover auto-sync** (1-take phone recording automatically denoised, mastered, transcribed, split into scenes, and synced via `faster-whisper`).

## Bundled Resources

Before running, fetch needed bundled files via `get_skill_resources` (or inspect them directly if workspace `/home/antigravity/ai-video-studio` already exists):
- `HUONG_DAN_SU_DUNG.md` — **Full Vietnamese user guide** (workflow, guided intake, input checklist, prompt templates, and CLI commands).
- `references/guided_intake.md` — **Proactive multiple-choice guided intake protocol** (read first whenever the user's request is brief or missing parameters).
- `references/schema_and_scenes.md` — Full JSON schema and all 6 modular scene types (`tv_chart_pan`, `tv_indicator_search`, `tv_search_results`, `tv_indicator_settings`, `screenshot_spotlight`, `concept_cards`).
- `references/prompt_templates.md` — Ready-to-use prompt templates and input specs.
- `scripts/generate_sfx_and_bgm.py` — Synthesizes 7 copyright-free SFX (`whoosh`, `pop`, `confetti`, `typing`, `alert`, `impact`, `click`) + inspirational BGM loop.
- `scripts/align_real_voice.py` — Masters real voice recordings (FFmpeg EQ/denoise/compressor/loudnorm) and aligns spoken words to multi-scene boundaries via local `faster-whisper` + monotonic DP.
- `scripts/build_audio.py` — Runs either Edge-TTS (with Vietnamese phonetic overrides & phrase-preserving subtitle chunking) or real-voice auto-sync, outputting `src/generated/active-project.json`.
- `scripts/build_html_player.py` — Wraps the rendered MP4 into a self-contained HTML5 video player with chapter jumps and 1-click MP4 download.
- `scripts/produce.sh` — Single-command end-to-end build + render runner.
- `assets/templates/ut-bot-demo.json` & `assets/templates/general-tips-template.json` — Reference project JSONs.
- `assets/remotion_template/` — Full Remotion React source (`tsconfig.json`, `remotion.config.ts`, `src/index.ts`, `src/Root.tsx`, `src/schema/videoSchema.ts`, `src/components/*.tsx`).

## Step 0: Proactive Guided Intake (Chủ Động Hỏi Gợi Ý Chọn Nhanh)

**NEVER guess missing creative direction when the user gives a short prompt.**
1. Read `references/guided_intake.md` and extract everything the user ALREADY specified (skip already-answered questions!).
2. If key parameters (visual format, content angle & Open Loop sequel, audience/tone, voice mode, `@handle`/asset) are missing, **proactively ask them in 1 single turn via `ask_question`** with `(Recommended)` on the first option and topic-specific suggestions tailored to what the user asked.
3. Wait for the user's selections, then proceed cleanly through Steps 1–4.

## Required Inputs From User

Collect or infer from the user's prompt:
1. **Topic / Content**: Indicator name + author + settings (for TradingView tutorials) OR app steps/screenshots OR educational tips/checklist.
2. **Channel Handle**: e.g. `@yourhandle` for the End Card CTA (default `@kenhtrading.ai`).
3. **Voice Mode**:
   - **Real voice (preferred for authenticity)**: User uploads 1 continuous audio/video file (`.m4a`, `.mp3`, `.wav`, `.ogg`, `.mp4`) reading the script. If they want to record first, output the numbered 8-line script (~30–35s) and wait for their upload!
   - **AI Voice (free Edge-TTS)**: `vi-VN-HoaiMyNeural` (female North, default) or `vi-VN-NamMinhNeural` (male), speed `"+14%"`.
4. **Next Episode Teaser (Open Loop)**: Title for the End Card (`VIDEO SAU: ...`) to boost follows.
5. **Optional Screenshots** (for `screenshot_spotlight` scenes): Staged under `public/images/<filename>` and referenced as `"images/<filename>"`.

## Step-by-Step Execution Procedure

### Step 1: Bootstrap Workspace (Skip if `/home/antigravity/ai-video-studio` already exists)
If `/home/antigravity/ai-video-studio/package.json` does not exist on the VM:
1. Install system & Python dependencies:
   ```bash
   sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg
   python3 -m pip install -q edge-tts numpy scipy faster-whisper
   ```
2. Initialize `/home/antigravity/ai-video-studio` and install Remotion packages:
   ```bash
   mkdir -p /home/antigravity/ai-video-studio/{src/schema,src/components,src/generated,scripts,projects,public/audio/sfx,public/audio/scenes,public/images,out}
   cd /home/antigravity/ai-video-studio
   npm init -y && npm pkg set type=module
   npm install --no-audit --no-fund remotion @remotion/cli @remotion/transitions @remotion/google-fonts react react-dom zod lucide-react
   npm install --no-audit --no-fund -D typescript @types/react tsx
   ```
3. Copy all bundled `assets/remotion_template/*` files into `/home/antigravity/ai-video-studio/` and `scripts/*` into `/home/antigravity/ai-video-studio/scripts/`, then run `python3 scripts/generate_sfx_and_bgm.py`.

### Step 2: Author the Project JSON (`projects/<slug>.json`)
Follow `references/schema_and_scenes.md`:
- Target **30–40 seconds total** (~90–115 Vietnamese words across 5–8 tight scenes).
- Use the proven retention arc:
  1. **Hook** (`hookTitleStyle: true`, gold+white 2-line title, benefit/free badge + confetti).
  2. **Action Steps** (`BƯỚC 1..N`, snappy `whip_left` transitions + `whoosh` SFX, spotlight/zoom/modal visuals).
  3. **Pattern Interrupt** (mid-video warning like *"Khoan hãy bấm vội!"* with red boxes + `alert` SFX).
  4. **Warning / Twist + Open Loop End Card** (`mood: "warning"`, `disclaimer` for finance compliance, `impact` shake/flash, `endCard` teasing the next video + CTA + `confetti`).
- Populate `highlightWords` on every scene with 2–4 punchy keywords so subtitles automatically highlight them in gold without breaking Vietnamese compound phrases.
- If the user wants to record **real voice**, present the numbered narration lines clearly FIRST, wait for their uploaded file (usually staged in `/home/antigravity/upload/<file>`), and proceed to Step 3!

### Step 3: Run Audio Sync & Remotion Render
- **AI Voice (Edge-TTS)**:
  ```bash
  cd /home/antigravity/ai-video-studio
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4
  ```
- **Real User Voice (1-take recording)**:
  ```bash
  cd /home/antigravity/ai-video-studio
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 /home/antigravity/upload/<user_recording>
  ```

### Step 4: Verify Quality & Deliver HTML5 Player Artifact
1. Inspect the rendered MP4 directly with `view_file` (`/home/antigravity/ai-video-studio/out/<slug>.mp4`) to check Vietnamese diacritics, audio pronunciation, subtitle chunking, zoom framing, and SFX balance. Fix any issues and re-render if needed.
2. **Always deliver an interactive HTML5 Video Player artifact** (Markdown `![](file.mp4)` does NOT play video in the UI):
   - Create `<Artifact Directory Path>/<slug>_player.html` via `write_to_file` with `ArtifactMetadata: { UserFacing: true, RequestFeedback: false }` (placeholder content), then populate it via:
     ```bash
     python3 /home/antigravity/ai-video-studio/scripts/build_html_player.py \
       /home/antigravity/ai-video-studio/out/<slug>.mp4 \
       /home/antigravity/ai-video-studio/src/generated/active-project.json \
       "<Artifact Directory Path>/<slug>_player.html"
     ```
3. Point the user to the HTML5 player artifact (to watch with audio & download MP4) and the full HD `1080×1920` path `out/<slug>.mp4`.
