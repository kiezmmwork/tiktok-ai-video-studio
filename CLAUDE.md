# CLAUDE.md — TikTok AI Video Studio

This repository is an automated **9:16 (`1080×1920`, 30fps, H.264)** TikTok/Reels/Shorts video production studio powered by **Remotion**, **Edge-TTS (free Vietnamese TTS)**, **faster-whisper (real user voiceover auto-sync)**, procedural copyright-free **SFX/BGM**, and an interactive **HTML5 preview player**.

## Key Commands

- **Stage 0A — Deconstruct competitor TikTok/Shorts video (download + Whisper transcript + pacing)**:
  ```bash
  python3 scripts/analyze_reference.py "<tiktok_url_or_mp4>"
  ```
- **Stage 0C — Automated Script QC Gate + Export 1-take recording sheet**:
  ```bash
  python3 scripts/validate_script.py projects/<slug>.json
  ```
- **Generate copyright-free SFX & BGM** (runs automatically if missing):
  ```bash
  python3 scripts/generate_sfx_and_bgm.py
  ```
- **End-to-end build with AI Voice (Edge-TTS)**:
  ```bash
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4
  ```
- **End-to-end build with Real User Voice (1-take recording auto-synced via Whisper)**:
  ```bash
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 /path/to/recording.m4a
  ```
- **Build self-contained HTML5 preview player** (with chapter jump & MP4 download):
  ```bash
  python3 scripts/build_html_player.py out/<slug>.mp4 src/generated/active-project.json out/<slug>_player.html
  ```
- **Type-check Remotion TypeScript components**:
  ```bash
  npx tsc --noEmit
  ```
- **Launch interactive Remotion Studio** (for live visual tweaking):
  ```bash
  npx remotion studio src/index.ts
  ```

## Architecture

- `src/schema/videoSchema.ts` — Zod schema defining all 6 modular scene types:
  - TradingView vector UI: `tv_chart_pan`, `tv_indicator_search`, `tv_search_results`, `tv_indicator_settings`
  - Extensible general scenes: `screenshot_spotlight` (any mobile/web app screenshot) and `concept_cards` (tips/checklists/comparisons)
- `src/components/TradingViewScenes.tsx` — Vector TradingView mobile UI, deterministic candlestick engine, Buy/Sell tags, animated typing, spotlight overlays, and vector settings modal.
- `src/components/GenericScenes.tsx` — Reusable `ScreenshotSpotlightScene` and `ConceptCardsScene`.
- `src/components/Overlays.tsx` — Dynamic navy/warning backgrounds, step headers, phone frame, confetti bursts, callout pills, end cards, compliance disclaimer, and keyword-highlighted Vietnamese subtitles.
- `scripts/build_audio.py` — Edge-TTS synthesis (with Vietnamese phonetic overrides for English trading terms & phrase-preserving subtitle chunking) + real-voice dispatch.
- `scripts/align_real_voice.py` — FFmpeg studio mastering (`highpass`, `afftdn`, `acompressor`, `loudnorm`) + local `faster-whisper` transcription + monotonic DP scene boundary splitting.
- `.claude/skills/tiktok-ai-video-studio/SKILL.md` — Full agent skill runbook for Claude Code.
- `.claude/commands/make-video.md` — `/make-video` slash command shortcut.

## Conventions When Editing or Generating Videos

0. **Proactive Guided Intake (ASK FIRST with multiple-choice options)**: Whenever the user invokes `/research-script`, `/make-video`, or asks to make a video without specifying format, content angle/open loop, audience/tone, voice mode, or `@handle`, **ask ONLY the missing items in 1 single turn as structured multiple-choice suggestions** (follow `.claude/skills/tiktok-ai-video-studio/references/guided_intake.md`, use `AskUserQuestion` in Claude Code when available, or a numbered A/B/C list with `(Khuyên dùng)` first). Never guess blindly and never re-ask details the user already gave.
1. Keep total script length around **100–165 Vietnamese words (~28–40 seconds at ~4.2 words/s)** across 5–8 crisp scenes.
2. Always include `highlightWords` per scene (2–4 key terms) for automatic gold subtitle emphasis.
3. For financial/trading videos, include a compliance `disclaimer` on warning scenes (`"Nội dung hướng dẫn, không phải lời khuyên đầu tư"`).
4. When the user wants to use their **real voice**, present the numbered narration lines FIRST (`research/<slug>_recording_sheet.md`) and wait for their audio file before running `produce.sh`.
5. Never use non-zero `pitch` with `edge-tts` (`vi-VN-HoaiMyNeural` / `vi-VN-NamMinhNeural` reject custom pitch on some endpoints); tempo adjustment is handled cleanly via FFmpeg `atempo` inside `scripts/build_audio.py`.
