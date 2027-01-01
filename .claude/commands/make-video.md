---
description: Produce a vertical 9:16 (1080x1920) TikTok/Reels/Shorts video using offline 48kHz VieNeu-TTS-Rust (33 voices + saved cloned voices in Voice Bank) or real user recording. Proactively asks multiple-choice suggestions if details are missing.
argument-hint: "[chủ đề hoặc projects/<slug>.json] [--voice-profile <id>] [--voice /path/to/recording.m4a] [--handle @kenhcuaban]"
---

Use the `tiktok-ai-video-studio` skill (`.claude/skills/tiktok-ai-video-studio/SKILL.md`) and `references/guided_intake.md` for:

$ARGUMENTS

Follow the workflow strictly:
1. **Check Offline Voice Bank & Proactive Guided Intake**:
   - Check if `~/.tiktok-voice-bank/bin/vieneu` is installed (if missing, offer/run `bash scripts/setup_vieneu.sh q8` so offline 48 kHz voice & cloning never get blocked).
   - Run `python3 scripts/voice_bank.py suggest` to surface saved cloned voices and 33 built-in 3-region presets.
   - If `$ARGUMENTS` is brief or missing choices (format, content angle/Open Loop, audience/tone, **Voice Bank choice**, `@handle`), **ask ONLY missing items in 1 compact turn as multiple-choice suggestions** (`AskUserQuestion` or numbered A/B/C list) and wait for the user's pick.
2. **If User Wants to Clone & Save a New Voice**:
   - Run `python3 scripts/voice_bank.py clone --ref <file> --id <slug> --name "<Name>" --start 0 --dur 4.5`, report the SECS score & preview path, then use `--voice-profile <slug>`.
3. **Validate, Build Audio & Render**:
   - Run `python3 scripts/validate_script.py projects/<slug>.json` (0 blocking errors).
   - Run `bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 [--voice-profile <id> | --voice <recording.m4a>]`.
   - Build interactive HTML5 player: `python3 scripts/build_html_player.py out/<slug>.mp4 src/generated/active-project.json out/<slug>_player.html`.
4. Report the MP4 path, HTML5 player path, duration, and voice profile used.
