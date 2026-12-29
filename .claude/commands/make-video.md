---
description: Produce a vertical 9:16 (1080x1920) TikTok/Reels/Shorts video automatically from a topic, TradingView indicator, app screenshots, or real voice recording.
argument-hint: "<chủ đề video> [--voice /path/to/recording.m4a] [--handle @kenhcuaban]"
---

Use the `tiktok-ai-video-studio` skill (`.claude/skills/tiktok-ai-video-studio/SKILL.md`) to produce a complete vertical 9:16 TikTok/Reels/Shorts video for the following request:

$ARGUMENTS

Follow the skill workflow strictly:
1. Check whether the user wants **Real Voice** (if so, output the numbered ~35s script first if no audio file was provided yet, and wait for their recording) or **Free Edge-TTS Vietnamese** (`vi-VN-HoaiMyNeural` / `vi-VN-NamMinhNeural`).
2. Author a valid project JSON under `projects/<slug>.json` using the modular schema in `references/schema_and_scenes.md`.
3. Run `bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 [optional_voice_file]`.
4. Generate the self-contained HTML5 preview player with `python3 scripts/build_html_player.py out/<slug>.mp4 src/generated/active-project.json out/<slug>_player.html`.
5. Report the output MP4 path, duration, and HTML5 player path clearly.
