---
name: tiktok-script-research
description: Zero-network-bash 3-track content research engine engineered for Claude.ai Web & Mobile Chat. Uses Claude's built-in Web Search for TradingView/app fact-checking with URL citations, analyzes user-pasted competitor links/transcripts or uploaded reference videos, turns custom notes/topic lists into series, checks anti-duplication via content_bank.py (stdlib), generates a Markdown Approval Report with 3 mandatory Hook options, scores scripts out of 100 via validate_script.py (stdlib), and outputs projects/<slug>.json + 1-tap mobile voice script ready for tiktok-ai-video-studio.
---

# TikTok Script Research & Architect — Claude.ai Chat Edition (Web & Mobile)

> **User Guide**: Full Vietnamese guide for phone/web Claude.ai users is bundled at `HUONG_DAN_SU_DUNG.md`.

## CRITICAL GOVERNANCE RULES (NON-NEGOTIABLE)
1. **95% INTENT ALIGNMENT GATE — NEVER ASSUME USER DECISIONS (`references/intent_95_protocol.md`):**
   - Compute the **Intent Clarity Score** across all user-owned decisions (Topic, Research Source, Audience/Tone, Goal/CTA/Duration, `@handle`, and Post-Research Hook pick).
   - If Clarity **< 95%**, NEVER infer or guess defaults on the user's behalf! Show the current clarity %, ask ONLY the missing user-decision questions as crisp `A / B / C` options (`(Khuyên dùng)` marked), and **STOP & WAIT** until Clarity >= **95%** (unless the user explicitly says *"Mặc định / bạn tự quyết"*).
2. **SEPARATION OF DUTIES — INDEPENDENT REVIEWER REQUIRED (`references/independent_reviewer_rubric.md`):**
   - NEVER self-approve your own script! Every compiled `projects/<slug>.json` MUST pass **BOTH**:
     - Automated deterministic Gate 1: `python3 scripts/independent_audit.py audit-script projects/<slug>.json` (`VERDICT: PASS`, score >= 85/100, 0 blocking defects), **AND**
     - An **Independent Reviewer Agent** (fresh read-only subagent `tiktok-quality-reviewer` on Claude Code/Antigravity, OR an isolated **Adversarial Blind Critic Pass** on `review/<slug>_blind_review_prompt.md` in Claude.ai Chat + deliver `blind_review_prompt.md` so user can also audit in a fresh second chat!).
3. **ZERO-NETWORK-BASH RULE:** NEVER run `curl`, `yt-dlp`, `pip install`, or `faster-whisper` inside bash. ALWAYS use Claude.ai's built-in **Web Search** for live fact-checking & URL citations!

## Stage 00: Auto-Detect 3 Tracks + 95% Intent Intake (`references/intent_95_protocol.md`)

Inspect the user's message and route automatically. If Clarity < 95%, ask ONLY missing items in 1 compact turn via `references/script_guided_intake.md` with `(Khuyên dùng)` first — NEVER silently guess!

1. **Track 1 (`web_topic` — Web / TradingView Fact-Check)**: User gives a keyword, niche, indicator, or app → use **Claude's built-in Web Search** to verify exact indicator/app name, exact author handle, exact default `Inputs`, and beginner pitfalls with **real URL citations**. NEVER invent authors or settings!
2. **Track 2 (`competitor_batch` — Đối thủ)**: User pastes 1 or multiple TikTok/Shorts links, transcripts, or captions (or uploads a reference script/file) → analyze Hook patterns, pacing, pain points, and gaps via Web Search / text analysis, summarize in a **Competitor Comparison Matrix**, and remodel 100% originally.
3. **Track 3 (`my_docs` — Tài liệu riêng của bạn)**: User uploads `.md`/`.txt`/`.csv` or pastes personal notes/topic list → read source material, cross-check against `content_bank.json`, fact-check any missing technical specs via Web Search, and break into chained episodes.

## Stage 0A: Anti-Duplication Check (`content_bank.py`)
```bash
python3 scripts/content_bank.py check "<topic>"
python3 scripts/content_bank.py open-loops
```

## Stage 0B: Markdown Approval Report — MANDATORY HUMAN DECISION CHECKPOINT!
Follow `references/research_report_template.md` and present `research/<slug>_research_report.md` containing ALL 5 mandatory sections (Track & Dedup, Pain Points/Matrix, **Fact-Check Table with Real Source URLs**, **3 Mandatory Hook Options**, Draft Structure + Open Loop).
**HARD STOP:** NEVER pick Hook 1 automatically! STOP and wait for the user to explicitly pick Hook 1 / 2 / 3 (and confirm any `[Cần bạn xác nhận]` items) so Intent Clarity reaches **>= 95%**!

## Stage 0C & 0D: Compile JSON With Emphasis + Auto Gate 1 Audit + Independent Review
Once user approves the Hook & facts:
1. Write `projects/<slug>.json` conforming to `references/schema_and_scenes.md` AND the **Anti-AI-Slop + Anti-Monotone rules** in `references/viral_formulas.md` (zero AI clichés, short punchy sentences mixed with clear steps, >= 3 concrete verified specs, `delivery` speed/pause/emphasis dynamics on >= 3 key scenes).
2. Run BOTH pure-stdlib QC gates automatically:
   ```bash
   python3 scripts/validate_script.py projects/<slug>.json
   python3 scripts/independent_audit.py audit-script projects/<slug>.json
   ```
   **HARD GATE:** If `independent_audit.py` returns `VERDICT: REVISE` (exit code 1) or score `< 85/100`, fix every defect and re-run (max 2 auto-fix loops; if a defect requires a human choice, STOP and ask the user!).
3. Execute **Independent Reviewer Verification** per `references/independent_reviewer_rubric.md` (spawn `tiktok-quality-reviewer` on Claude Code/Antigravity, or run the Blind Adversarial Critic Pass on `review/<slug>_blind_review_prompt.md` on Claude.ai Chat). Only after `VERDICT: PASS`, record in Content Bank:
   ```bash
   python3 scripts/content_bank.py add projects/<slug>.json --status approved --track <track>
   ```
4. Present:
   - The **Independent Audit Scorecard (`>= 85/100`, `VERDICT: PASS`)** + Blind Review summary,
   - Downloadable `projects/<slug>.json`, `review/<slug>_blind_review_prompt.md`, and updated `content_bank.json`,
   - Direct handoff to **`tiktok-ai-video-studio`** (which will run its own 95% Voice Casting check before rendering MP4!).
