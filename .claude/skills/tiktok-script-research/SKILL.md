---
name: tiktok-script-research
description: Upstream 3-track content research engine (Web/TradingView fact-checking with citations, single/batch competitor TikTok/Shorts deconstruction, or custom user docs/topic lists), anti-duplication content bank ledger, Markdown approval report with 3 mandatory Hook options, 100-point viral rubric QC, and handoff to tiktok-ai-video-studio. Use whenever the user wants to research topics, analyze competitor links, turn their own notes into scripts, plan a series, or validate a script before video rendering.
---

# TikTok Script Research & Architect (Upstream Stage 0)

> **User Guide**: Full Vietnamese usage guide, 3-track architecture, guided intake menu, and copy-paste prompts are bundled at `HUONG_DAN_SU_DUNG.md`.

## Stage 00: Auto-Detect Track + Proactive Guided Intake

First inspect what the user provided and **automatically route to 1 of 3 dedicated tracks** (if the prompt is empty/ambiguous, ask missing choices via `references/script_guided_intake.md` in 1 compact multiple-choice turn):

| Track | Auto-Detected Trigger | Primary Pipeline |
| :--- | :--- | :--- |
| **Track 1 — `web_topic`** | User provides a keyword, niche, indicator, or app name | Search Web / TradingView for verified facts with URL citations |
| **Track 2 — `competitor_batch`** | User provides 1 or multiple TikTok/Shorts URLs (or a `.txt` list of 5–10 links) | Run `python3 scripts/analyze_reference.py <url1> [url2...]` or `--file links.txt` to extract transcripts, WPM, 4.5s Hooks, and batch competitor matrix |
| **Track 3 — `my_docs`** | User provides their own notes, `.md`/`.txt`/`.csv` topic list, or knowledge doc | Parse user's source material, verify any missing technical facts on Web, and turn into chained episodes |

## Stage 0A: Anti-Duplication Check & Evidence-Based Research

1. **Always check Content Bank FIRST** (prevents duplicate topics & surfaces pending Open-Loop sequels):
   ```bash
   python3 scripts/content_bank.py check "<topic_or_keywords>"
   python3 scripts/content_bank.py open-loops
   ```
2. **Execute the detected Track**:
   - **Track 1 (`web_topic`)**: Use web search / docs lookup to verify exact indicator/app name, exact author handle (e.g., `QuantNomad`, `KivancOzbilgic`), exact default `Inputs`, and real beginner pitfalls. **Record real source URLs** — NEVER invent authors or parameters; mark any unverified detail as `[Cần bạn xác nhận]`.
   - **Track 2 (`competitor_batch`)**: Run `scripts/analyze_reference.py` (single or batch 5–10 links). Inspect `research/ref_*_analysis.json` and `research/batch_*_matrix.md`. Identify winning hook patterns, pacing (`wordsPerSec`), and gaps we can beat — ALWAYS remodel 100% originally (never copy verbatim).
   - **Track 3 (`my_docs`)**: Read the user's document/list, check every item against `content_bank.py`, cross-verify technical specs on Web if needed, and propose the episode outline preserving the user's unique perspective.

## Stage 0B: Generate Markdown Approval Report (`research/<slug>_research_report.md`) — STOP FOR USER APPROVAL!

Before writing `projects/<slug>.json`, read `references/research_report_template.md` and `references/viral_formulas.md`, then write **`research/<slug>_research_report.md`** containing ALL 5 mandatory sections:
1. **Track detected & Content Bank deduplication status**.
2. **Audience pain points** (+ competitor comparison matrix summary if Track 2).
3. **Fact-Check Table with Source Citations (URLs)**.
4. **3 Mandatory Hook Options (0–4s)** — each with verbatim Vietnamese Hook, psychological angle, retention rationale, and `(Khuyên dùng)` on the top pick.
5. **Draft Script Structure + Open Loop Sequel + Expected 100-Point Rubric Score**.

**Present the Markdown report cleanly and WAIT for the user to pick Hook 1 / 2 / 3 (or request edits) before moving to Stage 0C!** *(Only skip this pause if the user explicitly wrote "không cần duyệt, xuất thẳng JSON").*

## Stage 0C: Compile `projects/<slug>.json` + 100-Point Automated QC + Record in Content Bank

Once approved:
1. Compile the approved script into `projects/<slug>.json` conforming to `src/schema/videoSchema.ts` (all 6 modular scene types supported).
2. Run the **100-Point QC Gate**:
   ```bash
   python3 scripts/validate_script.py projects/<slug>.json
   ```
   - Must pass with **0 blocking errors** and target **>= 80/100** across: Hook (20) + Pacing/Pattern Interrupt (20) + Practical Value (20) + Open Loop CTA (20) + TikTok Policy & TTS Safety (20).
   - If any English terms lack Vietnamese phonetic overrides (when using Edge-TTS), add them to `VI_TTS_PHONETICS` in `scripts/build_audio.py` or set `scene.ttsText`.
3. Register the episode in the **Content Bank ledger**:
   ```bash
   python3 scripts/content_bank.py add projects/<slug>.json --status approved --track <web_topic|competitor_batch|my_docs>
   ```

## Stage 0D: Handoff to `tiktok-ai-video-studio` (`/make-video`)

Present the final 100-point scorecard, `projects/<slug>.json`, and the auto-exported 1-take recording sheet (`research/<slug>_recording_sheet.md`), then let the user choose:
- **Real Voice**: User records 1 take from `research/<slug>_recording_sheet.md` → `/make-video projects/<slug>.json --voice <recording.m4a>`
- **AI Voice (Edge-TTS)**: Run `/make-video projects/<slug>.json` directly!
