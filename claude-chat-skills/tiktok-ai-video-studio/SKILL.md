---
name: tiktok-ai-video-studio
description: Fully autonomous 9:16 TikTok/Reels/Shorts video studio & Voice Cloning Lab built for Claude.ai Web & Mobile Chat — Claude searches & previews 700+ Vietnamese 48 kHz AI voices, clones & A/B previews voices directly inside chat (outputting a playable HTML5 A/B comparison player + MP3 + ~17 KB reusable JSON profile to build a multi-voice Cloned Voice Bank in Claude Project Knowledge), mixes 7 SFX + BGM, and renders H.264 MP4 directly inside Claude Chat so the user NEVER leaves Claude to open another website.
---

# TikTok AI Video Studio & Voice Cloning Lab — Claude.ai Chat Edition

Designed so the user **NEVER has to open any external TTS website** — Claude handles **live voice search & preview (700+ 48 kHz Vietnamese AI voices), direct in-chat voice cloning with A/B listening preview, reusable Cloned Voice Bank management, SFX/BGM mixing, and 9:16 MP4 rendering** right inside Claude.ai Chat!

## CRITICAL CLAUDE.AI CHAT RULES (NON-NEGOTIABLE)

1. **95% INTENT ALIGNMENT GATE — NEVER ASSUME USER DECISIONS (`references/intent_95_protocol.md`):**
   - You MUST compute the **Intent Clarity Score** across all user-owned decision slots (Format, Voice Source, AI Voice Casting: Gender + Region + Style + Speed, Channel `@handle`, Audition/Clone Approval).
   - If Clarity **< 95%**, NEVER guess or silently pick defaults on the user's behalf! Report your current clarity %, ask ONLY the missing user-decision questions as crisp `A / B / C` suggestion options with `(Khuyên dùng)` marked, and **STOP & WAIT** until Clarity reaches **>= 95%** (or the user explicitly says *"Mặc định / bạn tự quyết"*).
2. **SEPARATION OF DUTIES — INDEPENDENT REVIEWER REQUIRED (`references/independent_reviewer_rubric.md`):**
   - The Author Agent NEVER self-approves!
   - `scripts/render_sandbox_video.py` **automatically runs Gate 1 (`audit-script`) BEFORE voice/render AND Gate 2 (`audit-video` + 6-frame `contact_sheet.png`) AFTER render**. Any `VERDICT: REVISE` hard-blocks delivery until fixed!
   - **On Claude Code / Antigravity:** You MUST spawn the separate read-only subagent **`tiktok-quality-reviewer`** (fresh context, ZERO author excuses) to inspect `projects/<slug>.json`, `review/<slug>_script_audit.json`, `review/<slug>_video_audit.json`, and `review/<slug>_contact_sheet.png` and return `VERDICT: PASS` | `REVISE` | `BLOCK_NEED_USER_DECISION`!
   - **On Claude.ai Chat (Web/Mobile):** After automated Gate 1 + Gate 2 pass, run a dedicated **Adversarial Blind Critic Pass** on `review/<slug>_blind_review_prompt.md` + `review/<slug>_contact_sheet.png` (actively hunting for >= 2 defects/assumptions before approving), AND always hand the user `review/<slug>_blind_review_prompt.md` + `review/<slug>_contact_sheet.png` so they can also drop them into a completely fresh second chat for a 100% isolated second opinion anytime!
3. **NEVER tell the user to open another website to generate or clone voiceover!** Claude MUST run `scripts/claude_voice_engine.py` and `scripts/render_sandbox_video.py` directly inside chat.
4. **NEVER run `npm install`, `edge-tts`, `pip install`, or Remotion/Chrome inside Claude.ai Chat.** Always use Pure-Python + Pillow + FFmpeg (`scripts/render_sandbox_video.py`) + bundled `assets/fonts/BeVietnamPro-*.ttf`.
5. **ALWAYS let the user LISTEN to a freshly cloned voice (A/B HTML player + MP3 + SECS score) BEFORE building a full video** whenever they ask to clone a voice or create a voice bank!
6. **One-Time Claude.ai Setting (Only if network egress is still OFF):**
   - If network calls fail with exit code `2`, give the user the exact 15-second 1-time toggle:
     > *Vào **Claude.ai → Settings → Capabilities → Code execution and file creation** → bật **Allow network egress = ON** → chọn **All domains** (hoặc thêm `api.vieneu.io`, `github.com`, `huggingface.co`) → mở chat mới!*

## Bundled Files

- `HUONG_DAN_SU_DUNG.md` — Full Vietnamese guide for phone/web Claude.ai users.
- `references/intent_95_protocol.md` — **Mandatory 95% Intent Alignment Gate & Human-vs-AI decision boundary.**
- `references/independent_reviewer_rubric.md` — **Mandatory Independent Reviewer Agent criteria (Gate 1: 8 criteria, Gate 2: 6 criteria, strict verdicts).**
- `references/guided_intake.md` — Proactive multiple-choice guided intake & 5-dimension AI Voice Casting menu.
- `references/schema_and_scenes.md` — JSON schema for all 6 scene types + Anti-Monotone `delivery` prosody controls.
- `scripts/independent_audit.py` — **Automated Gate 1 (`audit-script`) & Gate 2 (`audit-video` + `contact_sheet.png` + `blind_review_prompt.md`).**
- `scripts/claude_voice_engine.py` — **100% stdlib Auto-Voice (`cast`, `search`, `preview-cloud`) + Voice Cloning Lab (`clone-preview`, `preview-profile`, `bank-list`).**
- `scripts/render_sandbox_video.py` — **1-command 9:16 MP4 renderer with AUTOMATIC Gate 1 (pre-render) & Gate 2 (post-render) audit enforcement!**
- `scripts/align_offline_voice.py`, `scripts/generate_sfx_and_bgm.py`, `scripts/validate_script.py`, `assets/fonts/BeVietnamPro-*.ttf`, `assets/templates/`.

---

## Workflow A: Direct In-Chat Voice Cloning Studio & Voice Bank (Tạo, Nghe Thử A/B & Lưu Bộ Giọng Clone)

Whenever the user uploads an audio/video voice sample (their own voice or an authorized speaker) and wants to **clone a voice, hear how it sounds, and build their reusable Cloned Voice Bank**:

1. **Run `clone-preview` immediately:**
   ```bash
   python3 scripts/claude_voice_engine.py clone-preview "<uploaded_audio_or_video>" "out/<slug>" --name "<Tên hiển thị>"
   ```
   *(If the uploaded file is long or noisy at the start, pass `--start <sec> --dur 4.8` to pick the cleanest 4.8-second spoken segment.)*
2. **Present ALL 3 interactive outputs right in chat so the user can LISTEN & JUDGE immediately:**
   - **A/B HTML5 Preview Player (`out/<slug>_player.html`)** — let the user open/play it to compare **Giọng Gốc vs Giọng Clone** side-by-side + see the **SECS similarity score** (`>= 0.80` Rất giống / `0.70–0.79` Tốt / `< 0.70` Nên thử đoạn mẫu sạch hơn).
   - **Direct Audio Preview (`out/<slug>_preview.mp3`)** — 1-tap play on iOS/Android.
   - **Reusable Voice Profile (`out/<slug>.json`, ~17 KB)** + **`out/voice_bank.json`**.
3. **Iterate if needed (before committing to a full video!):**
   - Want to test a different sentence? Run `preview-profile out/<slug>.json out/test2.mp3 --text "<user's sentence>"`.
   - SECS score low or sample had background noise? Re-run `clone-preview` with `--start <new_sec> --dur 4.8` on a cleaner segment of the same uploaded file!
4. **Save into the user's "Bộ Giọng Clone" (Cloned Voice Bank):**
   - Tell the user: *"Nếu nghe đã ưng, bạn tải file `out/<slug>.json` (~17 KB) này và thả vào **Claude Project → Project Knowledge** (cùng các file giọng khác như `giong_2.json`, `giong_3.json`). Mọi cuộc chat sau trong Project, Claude sẽ tự quét thấy cả Bộ Giọng Clone của bạn qua `bank-list` để bạn chọn dùng lại cho 100 video!"*

---

## Workflow B: End-to-End 9:16 Video Production in Claude.ai Chat

### Step 0: Auto-Scan Cloned Voice Bank + Proactive Guided Intake + AI Voice Casting (1 Compact Turn)
1. First silently run `python3 scripts/claude_voice_engine.py bank-list` so if the user already has saved cloned voices (`*.json`) in their Claude Project, you list their REAL saved voice names right inside **Q4 Option B**!
2. Ask ONLY missing creative parameters via `references/guided_intake.md` with `(Khuyên dùng)` first.
3. **MANDATORY AI VOICE CASTING QUESTION:** Whenever the user chooses AI voice (or hasn't specified voice persona yet), you MUST explicitly ask their preferred:
   - **Giới tính:** Nam / Nữ
   - **Vùng miền:** Miền Bắc / Miền Nam / Miền Trung
   - **Phong cách giọng:** Tin tức rõ ràng · Nhẹ nhàng gần gũi · Trầm ấm chuyên gia · Vui nhộn TikToker · Kể chuyện truyền cảm · Mạnh mẽ cảnh báo cao
   - **Tốc độ nền:** Nhanh TikTok (`1.10x`) · Chuẩn tự nhiên (`1.05x`) · Chậm sâu (`0.96x`)
   - **Nghe thử 4s trước khi dựng MP4 hay xuất luôn?**

### Step 1: Write `projects/<slug>.json` With Anti-Monotone `delivery` & Pass Anti-AI-Slop Gate!
1. Author `projects/<slug>.json` conforming to `references/schema_and_scenes.md`:
   - **Anti-AI-Slop:** ZERO generic AI clichés (*"trong thế giới ngày nay"*, *"hãy cùng khám phá"*, *"không thể phủ nhận"*, *"đóng vai trò quan trọng"*...). Mix short punchy sentences (2–10 words) with clear steps, include >= 3 concrete numbers/UI labels/parameters!
   - **Anti-Monotone Voice Emphasis:** ALWAYS populate `delivery` (`tone`, `speed`, `pauseBeforeMs`, `pauseAfterMs`, `emphasisWords`, optional `cueTag`) on at least 3 key scenes (Hook faster `1.08–1.10x`, Warning slower `0.94–0.97x` + `pauseBeforeMs: 200`, CTA `1.00–1.03x`) so the AI voice sounds expressive and human — NEVER flat!
2. Run the automated QC & Anti-AI-Slop gate:
   ```bash
   python3 scripts/validate_script.py projects/<slug>.json
   ```
   **HARD GATE:** Must pass with **0 errors (0 AI-Slop blocks)**, `Văn mẫu AI phát hiện: 0`, `Điểm nhấn giọng đọc: CÓ BIẾN THIÊN ✓`, and **>= 85/100** before synthesizing voice!

### Step 2: Live Voice Casting & Optional 4s Audition
1. Run structured voice casting matching the user's Q4.2 answers:
   ```bash
   python3 scripts/claude_voice_engine.py cast --gender <nam|nu> --region <bac|nam|trung> --style <tin_tuc|nhe_nhang|tram_am|vui_nhon|ke_chuyen|manh_me>
   ```
2. Present the top 3–4 real 48 kHz voices returned. If the user wanted to hear a sample first (or is undecided), synthesize a 4s preview with `preview-cloud <voice_id> out/preview_<id>.mp3` and share the MP3 + HTML player!

### Step 3: 1-Command Dynamic Prosody Auto-Voice + 9:16 MP4 Render
- **Using a saved Cloned Voice from the user's Voice Bank (`*.json`):**
  ```bash
  python3 scripts/render_sandbox_video.py projects/<slug>.json out/<slug>.mp4 --voice-profile "<path/to/giong_cua_toi.json>" --speed <base_speed>
  ```
- **Using 700+ VieNeu v4 Free 48 kHz AI Voices (NO account/key needed, auto per-scene prosody!):**
  ```bash
  python3 scripts/render_sandbox_video.py projects/<slug>.json out/<slug>.mp4 --auto-voice <chosen_voice_id> --speed <base_speed>
  ```
- **Clone & Render in 1 step (when user explicitly asks to skip preview and render right away):**
  ```bash
  python3 scripts/render_sandbox_video.py projects/<slug>.json out/<slug>.mp4 --clone-from "<uploaded_audio>" --save-profile out/my_voice.json
  ```
- **Uploaded 1-Take Real Voice Recording:**
  ```bash
  python3 scripts/render_sandbox_video.py projects/<slug>.json out/<slug>.mp4 --voice "<uploaded_recording>"
  ```
- **Visual Draft Preview (`--no-voice`):**
  ```bash
  python3 scripts/render_sandbox_video.py projects/<slug>.json out/<slug>.mp4 --no-voice
  ```

Present `out/<slug>.mp4` directly to the user for 1-click download!
