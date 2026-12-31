---
description: Research a topic or competitor TikTok/Shorts link, verify facts, architect a viral 35s script, run automated QC validation, and output projects/<slug>.json + 1-take recording sheet ready for /make-video.
argument-hint: "<chủ đề / từ khóa / link TikTok-Shorts tham khảo / lập series N tập> [--handle @kenhcuaban]"
---

Use the `tiktok-script-research` skill (`.claude/skills/tiktok-script-research/SKILL.md`) to execute the full upstream research & scripting workflow for:

$ARGUMENTS

Execute strictly in order:
1. **Stage 0A (Research & Fact-Check)**:
   - If a TikTok/Shorts URL or local MP4 is supplied, run `python3 scripts/analyze_reference.py "<source>"` and inspect `research/ref_*_analysis.json`.
   - If a broad topic/niche is supplied, verify technical details (exact indicator/app name, author, settings, beginner pitfalls) and save `research/<slug>_brief.json`.
2. **Stage 0B (Viral Script Architect)**:
   - Craft an 85–120 word (~30–40s) Vietnamese script following Hook → Quick Win → Pattern Interrupt → Solution → Twist + Open Loop CTA + Compliance Disclaimer.
3. **Stage 0C (JSON Compile + Automated QC Gate)**:
   - Write `projects/<slug>.json` conforming to `src/schema/videoSchema.ts`.
   - Run `python3 scripts/validate_script.py projects/<slug>.json` and fix any errors or unmapped English TTS terms.
4. **Stage 0D (Handoff)**:
   - Present the QC report, the generated `projects/<slug>.json`, and the numbered 1-take recording sheet (`research/<slug>_recording_sheet.md`).
   - Ask whether the user wants to **record their real voice** (and pass the file to `/make-video`) OR **render immediately with free Edge-TTS**.
