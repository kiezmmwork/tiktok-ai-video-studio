---
description: Produce a vertical 9:16 (1080x1920) TikTok/Reels/Shorts video automatically. Proactively asks multiple-choice suggestions if key details are missing.
argument-hint: "[chủ đề hoặc projects/<slug>.json] [--voice /path/to/recording.m4a] [--handle @kenhcuaban]"
---

Use the `tiktok-ai-video-studio` skill (`.claude/skills/tiktok-ai-video-studio/SKILL.md`) and `references/guided_intake.md` to produce a complete vertical 9:16 TikTok/Reels/Shorts video for:

$ARGUMENTS

Follow the workflow strictly:
1. **Proactive Guided Intake (if details are missing)**:
   - If `$ARGUMENTS` is empty, brief, or missing key choices (format, content angle/open loop, audience/tone, voice mode, `@handle`), **ask only the missing items in 1 compact turn as multiple-choice suggestions** (use `AskUserQuestion` when available, or a numbered A/B/C list with `(Khuyên dùng)` first) and wait for the user's pick before writing JSON or rendering.
   - Skip intake if the user already provided a complete `projects/<slug>.json` + voice choice.
2. **Real Voice vs AI Voice**:
   - If the user picks **Real Voice** and hasn't supplied an audio file yet, write `projects/<slug>.json`, run `python3 scripts/validate_script.py projects/<slug>.json`, show the numbered 1-take recording sheet, and wait for their `.m4a/.mp3/.wav` file.
   - If **Edge-TTS** (or real voice file is already provided), proceed directly.
3. **Build & Render**:
   - Run `python3 scripts/validate_script.py projects/<slug>.json` (must have 0 blocking errors).
   - Run `bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 [optional_voice_file]`.
   - Generate the interactive HTML5 player: `python3 scripts/build_html_player.py out/<slug>.mp4 src/generated/active-project.json out/<slug>_player.html`.
4. Report the MP4 path, duration, and HTML5 player path clearly.
