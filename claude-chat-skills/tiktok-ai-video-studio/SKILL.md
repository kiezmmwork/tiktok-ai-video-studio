---
name: tiktok-ai-video-studio
description: Fully autonomous 9:16 TikTok/Reels/Shorts video studio built for Claude.ai Web & Mobile Chat — Claude searches 700+ Vietnamese 48 kHz AI voices, synthesizes per-scene voiceover (or clones & reuses a saved 17 KB voice profile), mixes 7 SFX + BGM, and renders H.264 MP4 directly inside Claude Chat so the user NEVER leaves Claude to open another website. Uses pure Python stdlib + Pillow + FFmpeg + bundled BeVietnamPro fonts (zero Node.js, zero npm).
---

# TikTok AI Video Studio — Claude.ai Chat Edition (100% Tự Động Trong Chat, Không Mở Web Ngoài)

Designed so the user **NEVER has to open any external TTS website or copy-paste scripts elsewhere** — Claude handles **voice selection (700+ Vietnamese 48 kHz AI voices), voice synthesis, voice cloning & reuse, SFX/BGM mixing, and 9:16 MP4 rendering** directly inside Claude.ai Chat!

## CRITICAL CLAUDE.AI CHAT RULES

1. **NEVER tell the user to go open another website to generate or download voiceover!** Claude MUST generate the voice itself directly via `scripts/claude_voice_engine.py` / `scripts/render_sandbox_video.py`.
2. **NEVER run `npm install`, `edge-tts`, `pip install`, or Remotion/Chrome inside Claude.ai Chat.** Always use the bundled Pure-Python + Pillow + FFmpeg engine (`scripts/render_sandbox_video.py`) + bundled `assets/fonts/BeVietnamPro-*.ttf`.
3. **One-Time Claude.ai Setting (Only if network egress is still OFF):**
   - If `python3 scripts/claude_voice_engine.py status` returns exit code `2` (network unreachable), give the user the **exact 15-second 1-time toggle inside Claude.ai Settings**:
     > *Vào **Claude.ai → Settings → Capabilities → Code execution and file creation** → bật **Allow network egress = ON** → chọn **All domains** (hoặc thêm `api.vieneu.io`; thêm `github.com`, `huggingface.co` nếu muốn Claude tự clone giọng ngay trong chat) → mở chat mới là Claude tự tạo giọng + xuất MP4 100% tự động!*
   - Meanwhile, immediately offer `--no-voice` visual draft or `--voice <recording>` if they want a preview right away.

## Bundled Files

- `HUONG_DAN_SU_DUNG.md` — Full Vietnamese guide for phone/web Claude.ai users (including the 1-time `Allow network egress` setup).
- `references/guided_intake.md` — Proactive multiple-choice guided intake menu.
- `references/schema_and_scenes.md` — JSON schema for all 6 scene types (`tv_chart_pan`, `tv_indicator_search`, `tv_search_results`, `tv_indicator_settings`, `screenshot_spotlight`, `concept_cards`).
- `scripts/claude_voice_engine.py` — **100% stdlib auto-voice & voice-cloning engine**:
  - `status` — checks VieNeu v4 Free API (`3,000 chars / 20 reqs per day`, NO account / NO API key needed!).
  - `search "<query>"` — searches **700+ 48 kHz Vietnamese voices** (`nu mien bac`, `nam mien nam`, `nam mien trung`, etc.) live from `api.vieneu.io`.
  - `clone <sample_audio> <out_profile.json>` — clones an uploaded 4–6s voice sample directly inside Claude's sandbox into a tiny **`~17 KB` reusable JSON profile**!
- `scripts/render_sandbox_video.py` — **1-command end-to-end 9:16 MP4 renderer** (auto-voice + Pillow + FFmpeg + 7 SFX + BGM + gold Vietnamese subtitles).
- `scripts/align_offline_voice.py` — Per-scene alignment & offline `silencedetect` voice slicer.
- `scripts/generate_sfx_and_bgm.py` — Pure NumPy/SciPy offline generator for 7 copyright-free SFX & BGM.
- `scripts/validate_script.py` — Pure Python stdlib 100-point viral QC scorer.
- `assets/fonts/BeVietnamPro-ExtraBold.ttf` & `BeVietnamPro-SemiBold.ttf` — Bundled Vietnamese fonts.
- `assets/templates/` — Reference JSONs (`ut-bot-demo.json`, `general-tips-template.json`).

## Step-by-Step Autonomous Workflow in Claude.ai Chat

### Step 0: Proactive Guided Intake (1 Compact Turn)
Extract everything the user already provided (skip answered items). Check if the user already attached a `.json` voice profile (`*.json` from Project Knowledge) or an audio sample! Ask ONLY missing items via `references/guided_intake.md` with `(Khuyên dùng)` marked first:
1. **Dạng hình ảnh (Format):** TradingView vector / Ảnh chụp app thật (`screenshot_spotlight`) / Thẻ kiến thức (`concept_cards`) / Kết hợp
2. **Góc nội dung & Tập sau (Open Loop):** Dynamically propose 3 concrete suggestions tailored to the user's topic
3. **Văn phong:** Người mới 35s / Chuyên sâu / Cảnh báo mạnh
4. **Chọn giọng đọc (Claude TỰ LÀM 100% NGAY TRONG CHAT — không cần mở web ngoài):**
   - `A. (Khuyên dùng) Tự chọn từ 700+ giọng AI 48 kHz 3 miền (VieNeu v4 Free — không cần tài khoản)` → bạn chỉ cần chọn **Nữ Bắc / Nam Bắc / Nữ Nam / Nam Nam / Trung** (hoặc để Claude đề xuất 4 giọng thật từ `claude_voice_engine.py search`!)
   - `B. Dùng lại giọng đã clone (~17 KB file .json lưu trong Claude Project)` — chỉ cần chọn nếu bạn đã lưu profile giọng trước đó
   - `C. Clone & Lưu một giọng mới ngay trong khung chat` — bạn thả 1 đoạn ghi âm/video 4–6 giây (giọng bạn hoặc giọng được cấp phép) → Claude tự clone, tự xuất file **`17 KB` `.json`** để bạn lưu vào Project dùng mãi mãi, và đọc video luôn!
   - `D. Ghép trực tiếp file thu âm thật của bạn` (thả 1 file `.m4a` ~35s vào chat)
5. **Tài sản minh họa (`XAUUSD` / `BTCUSDT` / `EURUSD`) & Kênh CTA (`@handle`)**

### Step 1: Write & Validate `projects/<slug>.json` (100-Point QC)
1. Author `projects/<slug>.json` conforming to `references/schema_and_scenes.md`.
2. Run:
   ```bash
   python3 scripts/validate_script.py projects/<slug>.json
   ```
   Ensure **0 blocking errors** and target **>= 80/100**.

### Step 2: Live Voice Discovery (Optional if User Wants to Pick a Specific Voice)
If the user asked for a specific gender/region (e.g. "giọng nam miền Nam ấm áp" or "đề xuất vài giọng nữ miền Bắc"):
```bash
python3 scripts/claude_voice_engine.py search "nam mien nam"
```
Present the top 4 real voices returned (with exact IDs like `ban-mai`, `huyen-my`, `chau-thao`, etc.) — OR if the user said `Mặc định`, pick the best matching ID immediately and proceed straight to Step 3!

### Step 3: 1-Command Auto-Voice + 9:16 MP4 Render!
Run **ONE single command** inside Claude.ai's container:
- **Mode A — Auto AI Voice (700+ VieNeu v4 48 kHz voices, NO account/key needed!):**
  ```bash
  python3 scripts/render_sandbox_video.py projects/<slug>.json out/<slug>.mp4 --auto-voice ban-mai
  ```
  *(Pass `--api-key "$VIENEU_API_KEY"` if the user has a VieNeu API key or cloud `clone_...` voice ID!)*
- **Mode B — Reuse Saved Cloned Voice Profile (`17 KB` JSON from Claude Project Knowledge):**
  ```bash
  python3 scripts/render_sandbox_video.py projects/<slug>.json out/<slug>.mp4 --voice-profile "<path/to/my_voice.json>"
  ```
- **Mode C — Clone New Voice Directly Inside Chat + Save Reusable 17 KB JSON + Render MP4:**
  ```bash
  python3 scripts/render_sandbox_video.py projects/<slug>.json out/<slug>.mp4 --clone-from "<uploaded_5s_audio>" --save-profile out/my_voice.json
  ```
  *(Always hand BOTH `out/<slug>.mp4` AND `out/my_voice.json` to the user, reminding them to save `my_voice.json` to Claude Project Knowledge for 1-click reuse in future videos!)*
- **Mode D — Uploaded 1-Take Real Voice Recording:**
  ```bash
  python3 scripts/render_sandbox_video.py projects/<slug>.json out/<slug>.mp4 --voice "<uploaded_recording>"
  ```
- **Mode E — Fast Visual Draft (`--no-voice`):**
  ```bash
  python3 scripts/render_sandbox_video.py projects/<slug>.json out/<slug>.mp4 --no-voice
  ```

Present `out/<slug>.mp4` directly to the user for 1-click download!
