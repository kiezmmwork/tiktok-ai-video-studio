# CLAUDE.md — TikTok AI Video Studio

This repository is an automated **9:16 (`1080×1920`, 30fps, H.264)** TikTok/Reels/Shorts video production studio powered by **Remotion**, **Edge-TTS (free Vietnamese TTS)**, **faster-whisper (real user voiceover auto-sync)**, procedural copyright-free **SFX/BGM**, and an interactive **HTML5 preview player**.

## Key Commands

- **Stage 0A — Content Bank anti-duplication & pending Open-Loop sequels**:
  ```bash
  python3 scripts/content_bank.py check "<topic>"
  python3 scripts/content_bank.py open-loops
  python3 scripts/content_bank.py add projects/<slug>.json --status approved --track web_topic
  ```
- **Stage 0A (Track 2) — Deconstruct 1 or batch 5–10 competitor TikTok/Shorts videos**:
  ```bash
  python3 scripts/analyze_reference.py "<url1>" ["<url2>" ...]
  python3 scripts/analyze_reference.py --file research/competitor_links.txt
  ```
- **Stage 0C — Automated 100-Point Script QC Gate + Export 1-take recording sheet**:
  ```bash
  python3 scripts/validate_script.py projects/<slug>.json
  ```
- **Voice Bank (Offline 48 kHz VieNeu-TTS-Rust — DEFAULT, zero cloud blocking)**:
  ```bash
  bash scripts/setup_vieneu.sh q8                                              # 1-time install (~186 MB Q8 GGUF + clone encoder)
  python3 scripts/voice_bank.py suggest                                        # List saved clones + 33 3-region presets
  python3 scripts/voice_bank.py clone --ref sample.m4a --id my_voice --name "Giọng Kênh"
  python3 scripts/voice_bank.py export --id my_voice --out my_voice.zip        # Backup / transfer across machines
  ```
- **Generate copyright-free SFX & BGM** (runs automatically if missing):
  ```bash
  python3 scripts/generate_sfx_and_bgm.py
  ```
- **End-to-end build with Offline VieNeu Voice (33 presets or saved cloned profile)**:
  ```bash
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 --voice-profile <voice_id>
  ```
- **End-to-end build with Real User Voice (1-take recording auto-synced via Whisper)**:
  ```bash
  bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 --voice /path/to/recording.m4a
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

0. **Proactive Guided Intake (ASK FIRST with multiple-choice options)**:
   - When invoking `/research-script` or `tiktok-script-research`, follow `.claude/skills/tiktok-script-research/references/script_guided_intake.md` (ask only missing script choices: entry source, hook angle, CTA goal, length/pacing, text-draft-first vs full JSON).
   - When invoking `/make-video` or `tiktok-ai-video-studio`, follow `.claude/skills/tiktok-ai-video-studio/references/guided_intake.md` (ask only missing production choices: visual format, content angle/open loop, audience/tone, voice mode, asset/`@handle`).
   - Always ask ONLY missing items in 1 single turn (use `AskUserQuestion` in Claude Code when available, or a numbered A/B/C list with `(Khuyên dùng)` first). Never re-ask details the user already gave.
1. Keep total script length around **100–165 Vietnamese words (~28–40 seconds at ~4.2 words/s)** across 5–8 crisp scenes.
2. Always include `highlightWords` per scene (2–4 key terms) for automatic gold subtitle emphasis.
3. For financial/trading videos, include a compliance `disclaimer` on warning scenes (`"Nội dung hướng dẫn, không phải lời khuyên đầu tư"`).
4. When the user wants to use their **real voice**, present the numbered narration lines FIRST (`research/<slug>_recording_sheet.md`) and wait for their audio file before running `produce.sh`.
5. Never use non-zero `pitch` with `edge-tts` (`vi-VN-HoaiMyNeural` / `vi-VN-NamMinhNeural` reject custom pitch on some endpoints); tempo adjustment is handled cleanly via FFmpeg `atempo` inside `scripts/build_audio.py`.
