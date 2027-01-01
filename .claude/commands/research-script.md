---
description: Run 3-track upstream research (Web/TradingView fact-check with citations, single/batch competitor links, or user docs), check content_bank.json, generate a Markdown approval report with 3 Hook options, score /100, and compile projects/<slug>.json for /make-video.
argument-hint: "[chủ đề / 1..10 link TikTok-Shorts / đường dẫn tài liệu riêng] [--handle @kenhcuaban]"
---

Use the `tiktok-script-research` skill (`.claude/skills/tiktok-script-research/SKILL.md`) for:

$ARGUMENTS

Execute strictly in order:
1. **Stage 00 (Auto-Detect Track & Guided Intake)**:
   - Automatically route to **Track 1 (`web_topic`)**, **Track 2 (`competitor_batch` — 1 or 5–10 links / `--file links.txt`)**, or **Track 3 (`my_docs` — user's own file/notes)**.
   - If key choices are missing, ask ONLY missing items in 1 compact turn via `references/script_guided_intake.md` (`AskUserQuestion` or numbered A/B/C list).
2. **Stage 0A (Anti-Duplication + Verified Research)**:
   - Run `python3 scripts/content_bank.py check "<topic>"` and `python3 scripts/content_bank.py open-loops`.
   - Execute the detected track (Web/TradingView search with real URL citations, `scripts/analyze_reference.py` batch competitor matrix, or parsing user docs). NEVER fabricate authors or indicator settings.
3. **Stage 0B (Markdown Approval Report — STOP & WAIT FOR USER PICK)**:
   - Write `research/<slug>_research_report.md` following `references/research_report_template.md` (must include **3 Hook options with rationale**, **Fact-Check table with source URLs**, **Content Bank status**, and **expected 100-point score**).
   - Present the report and ask the user to pick Hook 1 / 2 / 3 (or request edits) before generating `projects/<slug>.json`.
4. **Stage 0C & 0D (After Approval — JSON + 100-Point QC + Content Bank + Handoff)**:
   - Write `projects/<slug>.json`, run `python3 scripts/validate_script.py projects/<slug>.json` (target >= 80/100, 0 errors), and record it via `python3 scripts/content_bank.py add projects/<slug>.json --status approved --track <track>`.
   - Present the scorecard and `research/<slug>_recording_sheet.md` ready for `/make-video`.
