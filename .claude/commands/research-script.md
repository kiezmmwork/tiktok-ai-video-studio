---
description: Research a topic or competitor TikTok/Shorts link, proactively ask scriptwriting multiple-choice options (entry source, hook angle, CTA goal, length, draft vs JSON), run QC validation, and output projects/<slug>.json ready for /make-video.
argument-hint: "[chủ đề / từ khóa / link TikTok-Shorts / lập series] [--handle @kenhcuaban]"
---

Use the `tiktok-script-research` skill (`.claude/skills/tiktok-script-research/SKILL.md`) and `references/script_guided_intake.md` for:

$ARGUMENTS

Execute strictly in order:
1. **Stage 00 (Proactive Script Guided Intake)**:
   - Read `references/script_guided_intake.md`.
   - Extract anything already provided in `$ARGUMENTS` (never re-ask answered items — e.g., if a TikTok URL is provided, skip Q1).
   - If key scriptwriting choices are missing (entry source, Hook angle, CTA goal, length/pacing, text-draft-first vs full JSON + `@handle`), **proactively ask ONLY the missing items in 1 compact turn as multiple-choice suggestions** (use `AskUserQuestion` when available, or a numbered A/B/C menu with `(Khuyên dùng)` first) and wait for the user's pick.
2. **Stage 0A (Research & Fact-Check)**:
   - If a TikTok/Shorts URL or local MP4 is supplied, run `python3 scripts/analyze_reference.py "<source>"` and inspect `research/ref_*_analysis.json`.
   - If exploring a broad niche (Q1=A), propose **5 ranked viral ideas** (with Hook + Open Loop sequel) and let the user pick before full drafting.
   - Verify technical facts (exact indicator/app name, author, settings, pitfalls) and save `research/<slug>_brief.json`.
3. **Stage 0B & 0C (Viral Script + JSON + QC Gate)**:
   - If user chose **draft-first (Q5=B)** or **3 Hook options (Q2=D)**, show the text draft for quick approval first.
   - Compile to `projects/<slug>.json` conforming to `src/schema/videoSchema.ts` and run `python3 scripts/validate_script.py projects/<slug>.json` (must achieve 0 blocking errors).
4. **Stage 0D (Handoff to `/make-video`)**:
   - Present the QC report, `projects/<slug>.json`, and the numbered 1-take recording sheet (`research/<slug>_recording_sheet.md`), then let the user choose next step: thu âm giọng thật → `/make-video projects/<slug>.json --voice <file>` OR render ngay bằng Edge-TTS.
