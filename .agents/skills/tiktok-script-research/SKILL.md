---
name: tiktok-script-research
description: Upstream content research, competitor video deconstruction, series planning, viral 35-second script writing, and automated QC validation that outputs a production-ready projects/<slug>.json and 1-take recording sheet feeding directly into tiktok-ai-video-studio. Use when the user wants to brainstorm TikTok/Reels/Shorts topics, analyze a competitor TikTok/Shorts link, verify indicator/app facts, plan a multi-episode series, or write and validate a script before video rendering.
---

# TikTok Script Research & Architect (Upstream Stage 0)

Upstream research-to-script engine that connects seamlessly into **`tiktok-ai-video-studio`** (`projects/<slug>.json`).

## 4-Stage Upstream Workflow

### Stage 0A: Topic, Competitor & Fact Research
Support any of the 4 user entry points:
1. **Broad Niche / Keyword** (e.g., *"chỉ báo trade vàng cho người mới"*, *"mẹo AI cho dân văn phòng"*):
   - Research current high-demand pain points and propose **5 crisp episode ideas** ranked by viral potential, specifying for each: Hook angle, exact tool/indicator name, and Open Loop sequel.
2. **Competitor / Reference Video URL** (TikTok / YouTube Shorts / local MP4):
   - Run the deconstructor to extract transcript, pacing (`wordsPerSec`), hook timing, and stats:
     ```bash
     python3 scripts/analyze_reference.py "<URL_or_MP4>"
     ```
   - Read `research/ref_<id>_analysis.json`, break down **why** its Hook, Pattern Interrupt, and Open Loop worked, and remodel a **100% original, sharper version** (never plagiarize verbatim).
3. **Fact-Checking Technical Details** (TradingView indicator / Mobile App / Tool):
   - Verify exact indicator name, exact author handle (e.g., `QuantNomad`, `LuxAlgo`, `KivancOzbilgic`), exact settings field names (`Inputs`), and common beginner pitfalls before scripting.
4. **Multi-Episode Series Architecture** (e.g., `#seri100phuongphap`):
   - Design chained 3–10 episode arcs where Episode `N`'s End Card (`VIDEO SAU`) directly sets up Episode `N+1`'s Hook.

Save the verified brief to `research/<slug>_brief.json`.

### Stage 0B: Viral 35-Second Script Architecture
Read `references/viral_formulas.md`, then author the script strictly following the high-retention arc (**85–120 Vietnamese words total**, **~30–40 seconds**, zero fluff intros like *"Xin chào các bạn..."*):
1. **0–4s | Hook (`hookTitleStyle: true`)**: Hit a relatable constraint (*"chỉ có điện thoại"*, *"người mới"*) + free/fast benefit + high-search keyword + confetti badge.
2. **5–14s | Quick Win Steps**: Immediate actionable steps (`BƯỚC 1`, `BƯỚC 2`).
3. **15–18s | Pattern Interrupt**: Mid-video alert (*"Khoan hãy bấm vội!"*, *"90% người mới chọn nhầm!"*) with red alert boxes + `alert` SFX.
4. **19–28s | Precision Solution**: Exact pick (`BƯỚC 3` green spotlight) + Settings (`BƯỚC 4` modal) + Save/Retention habit (`BƯỚC 5`).
5. **29–35s | Twist + Open Loop CTA + Compliance**: Reveal default limitation + dramatic `impact` flash/shake + `VIDEO SAU` End Card teasing the sequel + `@handle` CTA + financial disclaimer (`"Nội dung hướng dẫn, không phải lời khuyên đầu tư"`).

### Stage 0C: Compile to `projects/<slug>.json` & Run Automated QC Gate
Map the approved script into a valid `VideoProjectSchema` JSON at `projects/<slug>.json` (using any of the 6 modular visual scene types: `tv_chart_pan`, `tv_indicator_search`, `tv_search_results`, `tv_indicator_settings`, `screenshot_spotlight`, `concept_cards`), then run the mandatory QC gate:

```bash
python3 scripts/validate_script.py projects/<slug>.json
```

Check and resolve every item reported:
- **0 Errors** required (fix any risky TikTok claim phrases or invalid visual kinds).
- Check **unmapped English terms** reported by QC: add phonetic Vietnamese entries to `VI_TTS_PHONETICS` in `scripts/build_audio.py` (or set `scene.ttsText`) if using Edge-TTS.
- Confirm every `highlightWords` phrase matches verbatim inside `narration`.

### Stage 0D: Handoff to Video Production (`tiktok-ai-video-studio`)
`validate_script.py` automatically generates `research/<slug>_recording_sheet.md` (numbered 1-take voice recording sheet).
- **If Real Voice Mode**: Present the numbered lines from `research/<slug>_recording_sheet.md`, wait for the user's `.m4a/.mp3/.wav` recording, then hand off to `bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 <recording>`.
- **If AI Voice Mode (Edge-TTS)**: Proceed straight to `bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4` + `python3 scripts/build_html_player.py ...`!
