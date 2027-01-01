---
name: tiktok-ai-video-studio
description: Zero-network, Pure-Python + Pillow + FFmpeg 9:16 TikTok/Reels/Shorts video studio specifically engineered for Claude.ai Web & Mobile Chat (no computer, no npm, no internet in bash required). Supports proactive multiple-choice guided intake, all 6 modular visual scenes (TradingView vector UI, real app screenshots with spotlight, concept cards), bundled Vietnamese BeVietnamPro fonts, 7 offline synthesized SFX + BGM, gold-highlighted Vietnamese subtitles, and offline FFmpeg silencedetect voice sync for uploaded phone recordings or web-generated/cloned AI voices.
---

# TikTok AI Video Studio — Claude.ai Chat Edition (Web & Mobile, Zero-Network Sandbox)

Engineered specifically to run **100% inside Claude.ai Chat (web & phone)** without ever hitting network blocks, `edge-tts` failures, or `npm install` errors!

## CRITICAL SANDBOX RULES (NEVER VIOLATE IN CLAUDE.AI CHAT!)

1. **NEVER run `edge-tts`, `gtts`, `curl`, `wget`, `pip install`, `npm install`, `yt-dlp`, or `setup_vieneu.sh` inside bash.** Claude.ai's code container blocks outbound network calls — trying them causes hangs and repeated failures!
2. **ALWAYS render with the bundled Pure-Python engine**: `scripts/render_sandbox_video.py` (uses ONLY pre-installed `python3`, `Pillow`, `numpy`, `scipy`, `ffmpeg`, and bundled `assets/fonts/BeVietnamPro-*.ttf`). It produces a crisp 9:16 H.264 MP4 with 7 SFX, BGM, whip-pan transitions, confetti, and gold-highlighted Vietnamese subtitles in ~25 seconds completely offline!
3. **NEVER stall on voice generation**: Follow the smooth **3-Option Mobile/Web Voice Workflow** below so the user never gets blocked.

## Bundled Files

- `HUONG_DAN_SU_DUNG.md` — Full Vietnamese guide for phone/web Claude.ai users (share whenever user asks how to use this skill).
- `references/guided_intake.md` — Proactive multiple-choice guided intake menu.
- `references/schema_and_scenes.md` — JSON schema for all 6 scene types (`tv_chart_pan`, `tv_indicator_search`, `tv_search_results`, `tv_indicator_settings`, `screenshot_spotlight`, `concept_cards`).
- `scripts/render_sandbox_video.py` — **Primary offline 9:16 MP4 renderer** (Pillow + FFmpeg + 7 SFX + BGM).
- `scripts/align_offline_voice.py` — Zero-network FFmpeg studio mastering + `silencedetect` scene cutter + Vietnamese subtitle builder.
- `scripts/generate_sfx_and_bgm.py` — Pure NumPy/SciPy offline generator for 7 copyright-free SFX & BGM.
- `scripts/validate_script.py` — Pure Python stdlib 100-point viral QC scorer + 1-take recording sheet exporter.
- `assets/fonts/BeVietnamPro-ExtraBold.ttf` & `BeVietnamPro-SemiBold.ttf` — Bundled Vietnamese fonts.
- `assets/templates/` — Reference JSONs (`ut-bot-demo.json`, `general-tips-template.json`).

## Step-by-Step Workflow in Claude.ai Chat

### Step 0: Proactive Guided Intake (ASK FIRST in 1 Compact Turn!)
Extract everything the user already provided (skip answered items). If key parameters are missing, ask ONLY the missing items as a crisp numbered A/B/C menu with `(Khuyên dùng)` marked first:
1. **Dạng hình ảnh (Format):** `A. (Khuyên dùng) TradingView vector` · `B. Ảnh chụp app thật (bạn tải 2–4 ảnh vào chat)` · `C. Thẻ kiến thức concept_cards` · `D. Kết hợp`
2. **Góc nội dung & Tập sau (Open Loop):** Dynamically propose 3 concrete suggestions tailored to the user's topic!
3. **Văn phong:** `A. (Khuyên dùng) Người mới 35s dễ hiểu` · `B. Chuyên sâu kỹ thuật` · `C. Cảnh báo sai lầm mạnh`
4. **Cách thêm giọng nói trên điện thoại/web (100% không bị chặn):**
   - `A. (Khuyên dùng — Giọng AI / Giọng Clone miễn phí trên điện thoại)` Claude xuất sẵn đoạn text sạch chuẩn dấu nghỉ → bạn dán vào web giọng AI miễn phí trên điện thoại (như **VieNeu Web `vieneu.io`** — có 33 giọng 3 miền & lưu giọng clone tái sử dụng trong tài khoản web, hoặc **Minimax / ElevenLabs Free / Vbee**) → tải `.mp3`/`.wav` rồi **thả vào khung chat này** để Claude ghép & xuất MP4!
   - `B. (Miễn phí 100% — Giọng thu âm thật trên điện thoại)` Claude xuất phiếu đọc 8 câu (~35s) → bạn thu 1 lượt bằng app Ghi âm điện thoại rồi **thả file `.m4a` vào khung chat này** → Claude tự lọc ồn phòng thu, cắt khớp từng cảnh & xuất MP4!
   - `C. (Xem trước hình ảnh ngay — chưa cần giọng)` Claude render ngay bản nháp MP4 có đầy đủ chữ động, phụ đề vàng, 7 SFX & nhạc nền trong ~25 giây để bạn duyệt trước, xong chỉ cần thả file giọng vào là ghép lại ngay!
5. **Tài sản minh họa (`XAUUSD` / `BTCUSDT` / `EURUSD`) & Kênh CTA (`@handle`)**

### Step 1: Write & Validate `projects/<slug>.json` (100-Point QC)
1. Author `projects/<slug>.json` conforming to `references/schema_and_scenes.md` (100–165 Vietnamese words / 28–40s, `highlightWords` on every scene, compliance `disclaimer` for finance).
2. Run:
   ```bash
   python3 scripts/validate_script.py projects/<slug>.json
   ```
   Ensure **0 blocking errors** and target **>= 80/100**.

### Step 2: Handle Voice Smoothly (Zero Network Errors!)
- **If the user ALREADY uploaded an audio/video voice file** (`.m4a`, `.mp3`, `.wav`, `.ogg`, `.mp4`): proceed immediately to Step 3 with `--voice <uploaded_path>`!
- **If the user chose Option A (Web AI / Cloned Voice) or Option B (Phone Recording) and hasn't uploaded the file yet**:
  - Present a **1-tap Copy Script Block** (all scenes joined cleanly with natural periods `.` for crisp pause detection — plus the numbered 8-line recording sheet) and clearly instruct them to upload the resulting `.mp3`/`.wav`/`.m4a` right into chat!
  - Optionally ALSO offer to render the visual draft (`--no-voice`) right now if they want to preview visuals while preparing audio.
- **If the user chose Option C (`--no-voice` preview)**: proceed directly to Step 3 with `--no-voice`.

### Step 3: Render Offline MP4 & Deliver Downloadable File
Run inside Claude.ai's container:
- **With uploaded voice file (AI web voice, cloned voice, or real phone recording):**
  ```bash
  python3 scripts/render_sandbox_video.py projects/<slug>.json out/<slug>.mp4 --voice "<uploaded_audio_path>"
  ```
- **Visual draft without voice (BGM + 7 SFX + animated visuals + subtitles):**
  ```bash
  python3 scripts/render_sandbox_video.py projects/<slug>.json out/<slug>.mp4 --no-voice
  ```
*(Default renders crisp `720×1280 @ 24fps` in ~25s for reliable Claude.ai timeout safety; add `--hd` for `1080×1920` if time permits).*

Present the output file `out/<slug>.mp4` directly to the user for 1-click download to their phone!
