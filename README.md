# TikTok AI Video Studio — Skill cho Claude.ai (Điện Thoại & Web), Claude Code & Antigravity

Hệ thống tự động hóa trọn gói từ **Nghiên cứu chủ đề & viết kịch bản (Tiền kỳ)** đến **Xuất video dọc 9:16 cho TikTok / Reels / YouTube Shorts (Sản xuất)**, hỗ trợ đầy đủ cả **Claude.ai trên trình duyệt/điện thoại (không cần máy tính)** lẫn **Claude Code trên PC/Mac**.

---

## Cách 1: Dùng Trên Claude.ai Chat — Điện Thoại / Web (100% Tự Động Trong Chat, KHÔNG Mở Web Ngoài)

Bộ 2 file `.zip` dưới đây được thiết kế **riêng cho Claude.ai Web & Điện thoại (không cần máy tính, không cần MCP, không cần đi ra mở website tạo giọng bên ngoài)**:
- **Claude tự tìm & sinh giọng 48 kHz ngay trong khung chat:** Tích hợp sẵn `scripts/claude_voice_engine.py` kết nối trực tiếp **VieNeu v4 Free API** (**700+ giọng AI tiếng Việt 3 miền 48 kHz**, không cần tài khoản/API key, miễn phí `3.000` ký tự/ngày ≈ 3–4 video/ngày), hỗ trợ cả **clone & lưu giọng vĩnh viễn (`~17 KB` `.json`) ngay trong khung chat**!
- **Pure-Python + Pillow + FFmpeg 9:16 Renderer (`render_sandbox_video.py`):** Không cần `npm install` hay Remotion; tích hợp sẵn font tiếng Việt `BeVietnamPro`, 6 dạng phân cảnh, 7 SFX + nhạc nền không bản quyền, phụ đề highlight vàng, xuất MP4 trong ~30 giây.

### Thiết Lập 1 Lần Duy Nhất Trong Claude.ai (30 Giây):
1. Tải 2 file `.zip` trực tiếp về điện thoại / máy:
   - **Skill 1 (Tiền kỳ — Nghiên cứu & Kịch bản):** [`dist/tiktok-script-research-claude.zip`](https://github.com/kiezmmwork/tiktok-ai-video-studio/raw/main/dist/tiktok-script-research-claude.zip)
   - **Skill 2 (Sản xuất — Tự tạo giọng + Dựng video MP4 9:16):** [`dist/tiktok-ai-video-studio-claude.zip`](https://github.com/kiezmmwork/tiktok-ai-video-studio/raw/main/dist/tiktok-ai-video-studio-claude.zip)
2. Mở **Claude.ai** → **Settings → Capabilities → Skills → Upload skill** → tải 2 file `.zip` lên và bật **ON**.
3. **Bật 1 công tắc để Claude tự gọi giọng (chỉ làm 1 lần):**
   - Trong **Settings → Capabilities → Code execution and file creation** → bật **ON: `Allow network egress`** → chọn **`All domains`** *(hoặc thêm `api.vieneu.io`, và `github.com`, `huggingface.co` nếu muốn Claude tự clone giọng ngay trong chat)*.
4. *(Mẹo giữ trí nhớ dài hạn)* Tạo 1 **Claude Project** tên `TikTok Studio` → lưu `content_bank.json` (và file giọng clone `my_voice.json` ~17 KB nếu có) vào **Project Knowledge** để mọi chat sau tự nhớ lịch sử & tái sử dụng đúng giọng của bạn!

### Quy Trình 100% Khép Kín Ngay Trong Khung Chat Claude:
1. **Bước 1 (`tiktok-script-research`):** Nhắn chủ đề → Claude tự dùng **Web Search** fact-check có link nguồn thật → đưa **3 phương án Hook** → bạn chọn Hook → Claude xuất `projects/<slug>.json` chuẩn 100 điểm.
2. **Bước 2 (`tiktok-ai-video-studio` — 1 Lệnh Ra Luôn Video Có Tiếng):**
   - **Giọng AI 48 kHz 3 miền (Mặc định):** Chọn Nam/Nữ Bắc–Trung–Nam (hoặc để Claude đề xuất 4 giọng thật từ 700+ giọng) → Claude tự gọi API sinh tiếng từng cảnh, trộn 7 SFX + nhạc nền, dựng 9:16 MP4 và trả thẳng file tải về!
   - **Clone & tái sử dụng giọng ngay trong chat:** Thả 1 file giọng mẫu 4–6 giây vào khung chat → Claude tự clone, tự xuất file **`17 KB` `my_voice.json`** (lưu vào Project Knowledge dùng mãi mãi) và đọc luôn toàn bộ video!
   - **Giọng thu âm thật:** Hoặc thả file `.m4a` đọc sẵn (~35s) để Claude lọc ồn phòng thu và cắt khớp tự động.

*(Mỗi file `.zip` đều đóng gói sẵn file `HUONG_DAN_SU_DUNG.md` tiếng Việt kèm mẫu prompt nhanh.)*

---

## Cách 2: Dùng Trên Máy Tính Với Claude Code (Remotion Full HD + VieNeu-TTS-Rust Offline 48 kHz)

Dành cho người dùng PC/Mac muốn chạy **Remotion 1080×1920 30fps** kết hợp **Kho Giọng Offline `VieNeu-TTS-Rust`** (tự sinh 33 giọng AI 3 miền & clone giọng lưu vĩnh viễn thành file `~17 KB` tại `~/.tiktok-voice-bank/voices/<id>.json` hoàn toàn miễn phí trên CPU):

```bash
git clone https://github.com/kiezmmwork/tiktok-ai-video-studio.git ai-video-studio
cd ai-video-studio

# 1. Cài công cụ nền + Kho Giọng Offline 48kHz VieNeu-TTS-Rust (Q8 186 MB + bộ clone giọng)
python3 -m pip install edge-tts numpy scipy faster-whisper yt-dlp pillow
npm install
bash scripts/setup_vieneu.sh q8
bash install-claude.sh

# 2. Mở Claude Code ngay trong thư mục dự án
claude
```

Trong Claude Code, cả 2 skill (**`tiktok-script-research`** + **`tiktok-ai-video-studio`**) và 2 lệnh **`/research-script`** + **`/make-video`** sẽ tự động nạp:

```text
# Giai đoạn 0 (Tiền kỳ): Nghiên cứu / bóc băng đối thủ -> viết kịch bản -> QC 100 điểm -> xuất JSON
/research-script Hướng dẫn cài chỉ báo SuperTrend trên TradingView điện thoại --handle @tenkenhcuaban

# Giai đoạn 1-5 (Sản xuất): Chuyển thẳng projects/<slug>.json thành video MP4 1080x1920 + HTML5 player
/make-video projects/supertrend-ep1.json
```

---

## Tính Năng Nổi Bật (6 Dạng Phân Cảnh Modular)

- **4 Scene TradingView Vector 100% sắc nét:** `tv_chart_pan` (nến động + zoom spotlight nút `Indicators` / `Unnamed Save`), `tv_indicator_search` (gõ phím tìm kiếm), `tv_search_results` (khung đỏ cảnh báo trùng tên + spotlight xanh lá chọn đúng tác giả), `tv_indicator_settings` (popup cài đặt `Inputs` + rung/chớp cảnh báo + End Card pháo giấy).
- **2 Scene Mở Rộng Cho Mọi Ngách:** `screenshot_spotlight` (zoom & khoanh vùng sáng trên ảnh chụp màn hình thật của bất kỳ app/website nào) và `concept_cards` (video kiến thức, mẹo vặt, checklist, so sánh).
- **Cổng Hiểu 95% Nhu Cầu & Casting Giọng AI Chi Tiết (`intent_95_protocol.md`):** Không tự suy diễn các quyết định của người dùng (Hook, Format, Giọng Nam/Nữ × Bắc/Nam/Trung × 6 phong cách Nhẹ nhàng/Trầm ấm/Tin tức/Vui nhộn/Kể chuyện/Mạnh mẽ × Tốc độ, `@handle`); luôn đặt câu hỏi gợi ý chọn nhanh cho đến khi đạt `>= 95%` độ rõ nhu cầu!
- **Chống Giọng Đều Đều & Chống AI Slop (`delivery` + `independent_audit.py`):** Biến thiên tốc độ/khoảng lặng/EQ từng cảnh theo cảm xúc (`Hook` nhanh → `Cảnh báo` chậm + ngừng 200ms → `CTA` ấm), tự động chặn 30 cụm văn mẫu AI.
- **Kiểm Duyệt Độc Lập 2 Tầng (`independent_audit.py` + `tiktok-quality-reviewer`):** Tự chạy **Gate 1 (Script/Anti-AI-Slop 8 tiêu chí)** trước khi lồng tiếng & **Gate 2 (MP4/Âm lượng/Dead-Air/Ảnh 6 khung `contact_sheet.png`)** sau render; tách riêng **Agent Kiểm Duyệt Độc Lập** (Subagent `.claude/agents/tiktok-quality-reviewer.md` trên Claude Code/Antigravity, hoặc Blind Critic Pass + gói `blind_review_prompt.md` cho chat độc lập trên Claude.ai).
- **Âm Thanh Không Bản Quyền:** 7 hiệu ứng SFX (`whoosh`, `pop`, `confetti`, `typing`, `alert`, `impact`, `click`) + nhạc nền instrumental tự tổng hợp bằng NumPy/SciPy hoàn toàn offline.

---

## Cấu Trúc Dự Án

```text
├── dist/
│   ├── tiktok-script-research-claude.zip         # Skill 1 upload lên Claude.ai Web/Mobile (Zero-Network)
│   └── tiktok-ai-video-studio-claude.zip         # Skill 2 upload lên Claude.ai Web/Mobile (Pure-Python+FFmpeg)
├── claude-chat-skills/                           # Mã nguồn 2 skill bản Claude.ai Chat (Web/Mobile)
├── .claude/                                      # Skill + /research-script + /make-video cho Claude Code (PC)
├── assets/fonts/                                 # Font tiếng Việt BeVietnamPro đóng gói sẵn
├── src/                                          # Thư viện Remotion React (cho PC)
├── scripts/
│   ├── render_sandbox_video.py                   # Engine render 9:16 Pure-Python + Pillow + FFmpeg (Claude.ai)
│   ├── align_offline_voice.py                    # Lọc ồn + cắt khớp giọng đọc offline FFmpeg silencedetect
│   ├── generate_sfx_and_bgm.py                   # Tổng hợp 7 SFX + nhạc nền không bản quyền
│   ├── validate_script.py                        # Chấm điểm QC 100 điểm + xuất phiếu thu âm 1 lượt (stdlib)
│   ├── content_bank.py                           # Sổ chống trùng lặp & theo dõi Open Loop (stdlib)
│   ├── setup_vieneu.sh & voice_bank.py           # Kho giọng 48 kHz VieNeu-TTS-Rust offline (PC)
│   ├── build_audio.py & align_real_voice.py      # Pipeline audio & faster-whisper (PC)
│   └── produce.sh                                # Lệnh chạy trọn gói Remotion (PC)
└── projects/                                     # Mẫu JSON kịch bản (TradingView & Kiến thức tổng quát)
```

---

## Mẫu Prompt Nhanh Trong Claude.ai Chat (Điện Thoại / Web)

- **Bắt đầu từ ý tưởng mới (Nghiên cứu + 3 Hook):**
  > `Dùng skill tiktok-script-research, nghiên cứu giúp tôi chủ đề cài chỉ báo SuperTrend trên TradingView điện thoại cho người mới trade vàng, kênh @tenkenhcuaban.`
- **Tạo bản nháp hình ảnh trước (Chưa cần file giọng):**
  > `Dùng skill tiktok-ai-video-studio, làm video từ kịch bản vừa chốt ở chế độ xem trước hình ảnh (chưa cần giọng) để tôi duyệt trước.`
- **Ghép giọng AI/Clone tải từ web (hoặc ghi âm điện thoại) để xuất MP4 hoàn chỉnh:**
  > *(Đính kèm file `.mp3` / `.wav` / `.m4a` vào khung chat)* `Dùng skill tiktok-ai-video-studio, ghép file giọng này vào kịch bản vừa rồi và xuất video MP4 9:16 cho tôi tải về.`
