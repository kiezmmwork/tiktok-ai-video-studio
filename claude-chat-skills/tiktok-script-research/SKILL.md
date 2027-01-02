---
name: tiktok-script-research
description: Zero-network-bash 3-track content research engine engineered for Claude.ai Web & Mobile Chat. Uses Claude's built-in Web Search for TradingView/app fact-checking with URL citations, analyzes user-pasted competitor links/transcripts or uploaded reference videos, turns custom notes/topic lists into series, checks anti-duplication via content_bank.py (stdlib), generates a Markdown Approval Report with 3 mandatory Hook options, scores scripts out of 100 via validate_script.py (stdlib), and outputs projects/<slug>.json + 1-tap mobile voice script ready for tiktok-ai-video-studio.
---

# TikTok Script Research & Architect — Claude.ai Chat Edition (Web & Mobile)

> **User Guide**: Full Vietnamese guide for phone/web Claude.ai users is bundled at `HUONG_DAN_SU_DUNG.md`.

## CRITICAL CLAUDE.AI SANDBOX RULES
- **NEVER run `curl`, `yt-dlp`, `pip install`, or `faster-whisper` inside bash** (Claude.ai's bash container has no outbound internet).
- **ALWAYS use Claude.ai's built-in Web Search tool** for Track 1 fact-checking & URL citations!
- Use the bundled **100% Python stdlib scripts** (`scripts/content_bank.py`, `scripts/validate_script.py`) which run instantly with zero installs.

## Stage 00: Auto-Detect 3 Tracks + Proactive Guided Intake

Inspect the user's message and route automatically (if brief/missing choices, ask ONLY missing items in 1 compact turn via `references/script_guided_intake.md` with `(Khuyên dùng)` first):

1. **Track 1 (`web_topic` — Web / TradingView Fact-Check)**: User gives a keyword, niche, indicator, or app → use **Claude's built-in Web Search** to verify exact indicator/app name, exact author handle, exact default `Inputs`, and beginner pitfalls with **real URL citations**. NEVER invent authors or settings!
2. **Track 2 (`competitor_batch` — Đối thủ)**: User pastes 1 or multiple TikTok/Shorts links, transcripts, or captions (or uploads a reference script/file) → analyze Hook patterns, pacing, pain points, and gaps via Web Search / text analysis, summarize in a **Competitor Comparison Matrix**, and remodel 100% originally.
3. **Track 3 (`my_docs` — Tài liệu riêng của bạn)**: User uploads `.md`/`.txt`/`.csv` or pastes personal notes/topic list → read source material, cross-check against `content_bank.json`, fact-check any missing technical specs via Web Search, and break into chained episodes.

## Stage 0A: Anti-Duplication Check (`content_bank.py`)
Run inside bash (pure Python stdlib — zero internet!):
```bash
python3 scripts/content_bank.py check "<topic>"
python3 scripts/content_bank.py open-loops
```
*(Tip for Claude.ai Projects: remind the user they can save `content_bank.json` in their Claude Project files so deduplication persists across chats!)*

## Stage 0B: Markdown Approval Report — STOP & WAIT FOR USER PICK!
Follow `references/research_report_template.md` and present a clean Markdown Research Report (`research/<slug>_research_report.md`) containing ALL 5 mandatory sections:
1. Track detected & Content Bank deduplication status.
2. Audience pain points (+ Competitor Matrix if Track 2).
3. **Fact-Check Table with Real Source URLs** (mark anything unverified as `[Cần bạn xác nhận]`).
4. **3 Mandatory Hook Options (0–4s)** with psychological angle & retention rationale (`(Khuyên dùng)` on pick #1).
5. Draft structure + Open Loop sequel + expected 100-point rubric score.

**STOP and ask the user to pick Hook 1 / 2 / 3 (or edits)** before compiling JSON.

## Stage 0C & 0D: Compile JSON With Emphasis + Anti-AI-Slop 100-Point QC
Once approved:
1. Write `projects/<slug>.json` conforming to `references/schema_and_scenes.md` AND the **Anti-AI-Slop + Anti-Monotone rules** in `references/viral_formulas.md`:
   - **Zero AI Slop:** NEVER use banned AI clichés (*"trong thế giới ngày nay"*, *"hãy cùng khám phá"*, *"không thể phủ nhận"*, *"tối ưu hóa hiệu quả"*, *"đừng bỏ lỡ cơ hội"*...). Write natural spoken Vietnamese with short punch sentences (2–10 words) mixed with clear steps, and >= 3 concrete verified numbers/UI labels/parameters!
   - **Built-in Voice Emphasis (`delivery`):** ALWAYS add `delivery` (`tone`, `speed`, `pauseBeforeMs`, `pauseAfterMs`, `emphasisWords`, optional `cueTag`) on at least 3 key scenes (Hook faster `1.09x`, Warning/Pattern Interrupt slower `0.95x` + `pauseBeforeMs: 200`, CTA `1.01x`) so voiceover sounds expressive and human — NEVER flat!
2. Run the pure-stdlib 100-point QC & Anti-AI-Slop gate:
   ```bash
   python3 scripts/validate_script.py projects/<slug>.json
   python3 scripts/content_bank.py add projects/<slug>.json --status approved --track <track>
   ```
   **HARD GATE:** Must achieve **0 blocking errors (0 AI-Slop blocks)**, `Văn mẫu AI phát hiện: 0`, `Điểm nhấn giọng đọc: CÓ BIẾN THIÊN ✓`, and **>= 85/100**! If `validate_script.py` flags ANY AI cliché, run-on sentence, or flat prosody, rewrite & re-validate BEFORE handing off!
3. Present:
   - The 100-point scorecard + Anti-AI-Slop & Voice Emphasis report,
   - Downloadable `projects/<slug>.json` & updated `content_bank.json`,
   - Direct handoff prompt so **`tiktok-ai-video-studio`** immediately casts the user's preferred AI/cloned voice and renders the 9:16 MP4 right inside this same Claude chat — without leaving Claude!
