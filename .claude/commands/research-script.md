---
description: Research a topic or competitor TikTok/Shorts link, proactively clarify direction via multiple-choice options, architect a viral 35s script, run QC validation, and output projects/<slug>.json ready for /make-video.
argument-hint: "[chủ đề / từ khóa / link TikTok-Shorts / lập series] [--handle @kenhcuaban]"
---

Use the `tiktok-script-research` skill (`.claude/skills/tiktok-script-research/SKILL.md`) and `references/guided_intake.md` for:

$ARGUMENTS

Execute strictly in order:
1. **Stage 00 (Proactive Guided Intake)**:
   - If `$ARGUMENTS` is empty or missing key direction (entry type, target visual format, audience/tone, voice mode, `@handle`), **proactively ask only the missing items in 1 turn as multiple-choice suggestions** (use `AskUserQuestion` when available, or a clean numbered A/B/C list with `(Khuyên dùng)` first) and wait for the user's pick.
2. **Stage 0A (Research & Fact-Check)**:
   - If a TikTok/Shorts URL or local MP4 is supplied, run `python3 scripts/analyze_reference.py "<source>"` and inspect `research/ref_*_analysis.json`.
   - If a broad topic/niche is supplied, verify technical facts (exact indicator/app name, author, settings, pitfalls) and propose 3–5 concrete episode angles for the user to pick from (or proceed with their chosen angle) and save `research/<slug>_brief.json`.
3. **Stage 0B & 0C (Viral 35s Script + JSON + QC Gate)**:
   - Write `projects/<slug>.json` conforming to `src/schema/videoSchema.ts`.
   - Run `python3 scripts/validate_script.py projects/<slug>.json` and fix any blocking errors or unmapped English TTS terms.
4. **Stage 0D (Handoff)**:
   - Present the QC report, `projects/<slug>.json`, and the numbered 1-take recording sheet (`research/<slug>_recording_sheet.md`), then offer the next step via multiple-choice options (thu âm giọng thật → `/make-video --voice`, hoặc render ngay bằng Edge-TTS).
