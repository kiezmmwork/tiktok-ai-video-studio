# TikTok AI Video Studio — Skill cho Claude.ai (Điện Thoại & Web), Claude Code & Antigravity

Hệ thống tự động hóa trọn gói từ **Nghiên cứu chủ đề & viết kịch bản (Tiền kỳ)** đến **Xuất video dọc 9:16 cho TikTok / Reels / YouTube Shorts (Sản xuất)**, hỗ trợ đầy đủ cả **Claude.ai trên trình duyệt/điện thoại (không cần máy tính)** lẫn **Claude Code trên PC/Mac**.

---

## Cách 1: Dùng Trên Claude.ai Chat — Điện Thoại / Web (KHÔNG Cần Máy Tính — Khuyên Dùng)

Bộ 2 file `.zip` dưới đây được thiết kế **riêng cho sandbox khép kín không có mạng của Claude.ai**:
- **Không cần máy tính, không cần `npm install`, không cần `edge-tts`, không bao giờ bị treo hay chặn mạng!**
- Tích hợp sẵn **Pure-Python + Pillow + FFmpeg 9:16 Renderer** (`render_sandbox_video.py`), **font tiếng Việt `BeVietnamPro`** có sẵn trong ZIP, **7 hiệu ứng SFX + nhạc nền tự tổng hợp offline**, phụ đề highlight vàng, chuyển cảnh whip-pan, và **bộ lọc âm + cắt khớp giọng đọc offline (`silencedetect`)**.

### Tải & Cài 2 Skill trong 30 giây:
1. Tải 2 file `.zip` trực tiếp về điện thoại / máy:
   - **Skill 1 (Tiền kỳ — Nghiên cứu & Kịch bản):** [`dist/tiktok-script-research-claude.zip`](https://github.com/kiezmmwork/tiktok-ai-video-studio/raw/main/dist/tiktok-script-research-claude.zip)
   - **Skill 2 (Sản xuất — Dựng video MP4 9:16):** [`dist/tiktok-ai-video-studio-claude.zip`](https://github.com/kiezmmwork/tiktok-ai-video-studio/raw/main/dist/tiktok-ai-video-studio-claude.zip)
2. Mở **Claude.ai** (trên trình duyệt điện thoại hoặc desktop) → **Settings → Capabilities → Skills → Upload skill** → tải lần lượt 2 file `.zip` trên lên và bật **ON**.
3. *(Mẹo giữ trí nhớ dài hạn)* Tạo 1 **Claude Project** tên `TikTok Studio` → sau mỗi tập, lưu file `content_bank.json` vào **Project Knowledge** để mọi cuộc chat sau tự tránh trùng chủ đề & nối tiếp tập sau (Open Loop)!

### Quy Trình 3 Bước Làm Video Ngay Trên Điện Thoại (Không Bao Giờ Bị Chặn Giọng):
1. **Bước 1 — Nghiên cứu & Chốt Kịch Bản (`tiktok-script-research`):**
   Nhắn chủ đề (hoặc dán link/ghi chú đối thủ) → Claude tự dùng **Web Search** kiểm chứng thông số/tác giả có link nguồn thật → trả về **Báo cáo + 3 phương án Hook** → bạn chọn Hook ưng ý → Claude xuất `projects/<slug>.json` (chấm điểm QC 100 điểm) + **khối lời thoại 1 chạm copy**.
2. **Bước 2 — Tạo / Chọn Giọng Đọc Miễn Phí (3 Cách Linh Hoạt):**
   - **Cách A (Giọng AI 3 miền / Giọng Clone tái sử dụng miễn phí trên web điện thoại):** Copy khối lời thoại 1 chạm → dán vào web TTS trên trình duyệt điện thoại như **VieNeu Web (`vieneu.io`)** (33 giọng Bắc-Trung-Nam & lưu giọng clone tái sử dụng trong tài khoản web), **Minimax / ElevenLabs Free / Vbee** → tải `.mp3`/`.wav` rồi **thả vào khung chat Claude**.
   - **Cách B (Giọng thu âm thật 100% miễn phí):** Mở app Ghi âm trên điện thoại đọc 1 lượt ~35 giây → **thả file `.m4a` vào khung chat Claude**.
   - **Cách C (Xem trước bản nháp ngay):** Bảo Claude render bản nháp hình ảnh + chữ động + 7 SFX + nhạc nền (`--no-voice`) trong ~25 giây để duyệt trước, rồi thả giọng vào ghép sau!
3. **Bước 3 — Xuất MP4 9:16 Tải Về Điện Thoại (`tiktok-ai-video-studio`):**
   Claude tự chạy `render_sandbox_video.py` (100% offline trong ~25 giây) → lọc tạp âm phòng thu, cắt khớp từng cảnh, dựng 6 loại đồ họa vector/ảnh thật, ghép phụ đề vàng + 7 SFX + nhạc nền → trả file **`.mp4` 9:16** để bạn bấm tải thẳng về máy đăng TikTok!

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
- **Chủ Động Hỏi Gợi Ý Chọn Nhanh (Guided Intake):** Cả 2 skill đều tự nhận diện thông tin còn thiếu và đưa menu `A / B / C` có nhãn `(Khuyên dùng)` trong 1 lượt duy nhất để bạn chọn nhanh (ví dụ: `1A, 2A, 3A, 4A, kênh @tenkenh` hoặc nhắn `Mặc định`).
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
