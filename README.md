# TikTok AI Video Studio — Skill cho Claude & Antigravity

Hệ thống tự động hóa hoàn toàn việc sản xuất video dọc **9:16 (`1080×1920`, 30fps, H.264)** cho **TikTok / Reels / YouTube Shorts** bằng **Remotion + Edge-TTS / Giọng thu âm thật (`faster-whisper`) + SFX/BGM tự tổng hợp + Trình phát HTML5**.

Được đóng gói chuẩn tương thích cả **Claude Code**, **Claude.ai / Claude Desktop** và **Antigravity**.

---

## Tính Năng Nổi Bật

- **Giao diện Vector 100% sắc nét (Remotion + React):**
  - 4 scene chuyên biệt cho hướng dẫn **TradingView trên điện thoại** (`tv_chart_pan`, `tv_indicator_search`, `tv_search_results`, `tv_indicator_settings`) — nến động, zoom spotlight nút `Indicators` / `Unnamed Save`, gõ tìm kiếm, khung đỏ cảnh báo trùng tên, spotlight xanh lá chọn tác giả, bảng cài đặt vector, hiệu ứng rung/chớp cảnh báo và End Card pháo giấy.
  - 2 scene mở rộng cho **mọi ngách nội dung khác**: `screenshot_spotlight` (zoom + khoanh sáng ảnh chụp màn hình bất kỳ app/website nào) và `concept_cards` (video kiến thức, mẹo vặt, checklist, so sánh).
- **3 Chế Độ Giọng Đọc Miễn Phí 100% (Không Bao Giờ Bị Chặn Mạng):**
  1. **VieNeu-TTS-Rust Offline 48 kHz (MẶC ĐỊNH — Apache 2.0, chạy CPU ~20s/video):**
     - **33 giọng AI 3 miền** (21 Bắc, 2 Trung, 10 Nam — đủ Nam/Nữ, tự đọc chuẩn số & từ Anh–Việt).
     - **Clone & Lưu Giọng Vĩnh Viễn (`~/.tiktok-voice-bank/voices/<id>.json`):** Chỉ cần 3.5–5 giây mẫu giọng rõ → lưu thành profile **~17 KB** kèm điểm **SECS** → tái sử dụng mãi mãi cho 100 video chỉ với `--voice-profile <id>` (có lệnh `export`/`import` mang sang máy khác!).
  2. **Giọng thu âm thật (Auto-Sync bằng `faster-whisper`):** Bạn chỉ cần đọc 1 lượt ~35 giây trên điện thoại (`.m4a`, `.mp3`, `.wav`, `.mp4`), hệ thống tự lọc tạp âm, chuẩn hóa phòng thu (`EQ + Compressor + Loudnorm`), tự tách chuẩn từng cảnh và khớp phụ đề.
  3. **Edge-TTS Online (Dự phòng tự động):** Tự dự phòng hai chiều khi chưa cài VieNeu hoặc khi làm video tiếng Anh thuần.
- **Âm Thanh Không Bản Quyền:** Tự tổng hợp 7 hiệu ứng SFX (`whoosh`, `pop`, `confetti`, `typing`, `alert`, `impact`, `click`) và nhạc nền instrumental lặp mượt.
- **Trình Phát HTML5 Tự Chứa:** Xuất file `.html` mở xem trực tiếp có tiếng, nhảy nhanh từng phân cảnh và nút tải MP4.

---

## Cài Đặt & Sử Dụng Với Claude

### Cách 1: Dùng trực tiếp trong Claude Code (Khuyên dùng)

```bash
git clone https://github.com/kiezmmwork/tiktok-ai-video-studio.git ai-video-studio
cd ai-video-studio

# 1. Cài công cụ nền + Kho Giọng Offline 48kHz VieNeu-TTS-Rust (Q8 186 MB + bộ clone giọng)
python3 -m pip install edge-tts numpy scipy faster-whisper yt-dlp
npm install
bash scripts/setup_vieneu.sh q8
bash install-claude.sh

# 2. Mở Claude Code ngay trong thư mục dự án
claude
```

Trong Claude Code, cả 2 skill (**`tiktok-script-research`** + **`tiktok-ai-video-studio`**) và 2 lệnh **`/research-script`** + **`/make-video`** sẽ tự động nạp:

```text
# Giai đoạn 0 (Tiền kỳ): Nghiên cứu chủ đề / bóc tách link đối thủ -> viết kịch bản -> QC -> xuất JSON & phiếu thu âm
/research-script Hướng dẫn cài chỉ báo SuperTrend trên TradingView điện thoại --handle @tenkenhcuaban

# Hoặc bóc tách 1 link TikTok đối thủ để học cấu trúc & viết lại bản hay hơn:
/research-script https://vt.tiktok.com/... --handle @tenkenhcuaban

# Giai đoạn 1-5 (Sản xuất): Chuyển thẳng projects/<slug>.json thành video MP4 1080x1920 + trình phát HTML5
/make-video projects/supertrend-ep1.json --voice /duong/dan/ghi_am.m4a
```

### Cách 2: Cài Global cho Claude Code (Dùng được ở mọi thư mục)

```bash
bash install-claude.sh
```
Lệnh này tự động sao chép cả 2 skill vào `~/.claude/skills/` và 2 lệnh `/research-script`, `/make-video` vào `~/.claude/commands/`.

### Cách 3: Dùng trên Claude.ai / Claude Desktop (Upload file `.zip`)

1. Tải sẵn 2 tệp trong thư mục `dist/` của repo công khai này:
   - [`dist/tiktok-script-research-claude.zip`](https://github.com/kiezmmwork/tiktok-ai-video-studio/raw/main/dist/tiktok-script-research-claude.zip) *(Tiền kỳ: chủ động hỏi gợi ý, nghiên cứu, bóc băng đối thủ, viết & QC kịch bản)*
   - [`dist/tiktok-ai-video-studio-claude.zip`](https://github.com/kiezmmwork/tiktok-ai-video-studio/raw/main/dist/tiktok-ai-video-studio-claude.zip) *(Sản xuất: chủ động hỏi gợi ý, giọng đọc/Whisper, Remotion render MP4 & HTML5 player)*
2. Vào **Claude.ai** hoặc **Claude Desktop** → **Settings → Capabilities → Skills → Upload skill** để tải 2 file `.zip` lên.

---

## Cơ Chế Skill Chủ Động Hỏi Gợi Ý Chọn Nhanh (Guided Intake)

Bạn **không cần phải nhớ hay gõ dài dòng tất cả thông số mỗi lần dùng**. Cả 2 skill đều có **bộ câu hỏi gợi ý chọn nhanh riêng biệt** phù hợp đúng giai đoạn (dùng `AskUserQuestion` trên Claude Code, `ask_question` trên Antigravity, hoặc bảng `A / B / C` có nhãn `(Khuyên dùng)` trên Claude.ai — luôn **tự bỏ qua câu nào bạn đã nêu sẵn**):

### 1. Khi gọi Skill Nghiên cứu & Tạo Kịch bản (`/research-script` / `tiktok-script-research`)
Ví dụ gõ ngắn: `/research-script chủ đề trade vàng cho người mới` → Skill sẽ chủ động hỏi các lựa chọn chuyên sâu cho **kịch bản**:
1. **Nguồn khởi đầu:** Đề xuất 5 ý tưởng hot theo ngách / Bóc tách link TikTok đối thủ (`analyze_reference.py`) / Lập chuỗi Series 3–5 tập nối đuôi / Fact-check & viết thẳng 1 chủ đề
2. **Góc đánh Hook (2 giây đầu):** Nỗi đau + Miễn phí điện thoại / Cảnh báo sai lầm / Bóc sự thật / Viết sẵn 3 Hook để bạn chọn
3. **Mục tiêu chuyển đổi (CTA):** Kéo Follow (Open Loop tập sau) / Kéo Comment / Kéo Lưu video (Save)
4. **Độ dài & Nhịp độ:** Chuẩn viral 30–38s (~110–155 từ) / Siêu ngắn 15–25s / Chuyên sâu 45–60s
5. **Mức độ bàn giao:** Xuất trọn bộ `projects/<slug>.json` + QC + Phiếu thu âm 1 lượt / Hoặc chỉ xuất bản thảo text để bạn duyệt câu chữ trước

*(Quy tắc chi tiết: [`script_guided_intake.md`](.claude/skills/tiktok-script-research/references/script_guided_intake.md))*

### 2. Khi gọi Skill Sản xuất Video (`/make-video` / `tiktok-ai-video-studio`)
Ví dụ gõ ngắn: `/make-video làm video về chỉ báo RSI` → Skill sẽ chủ động hỏi các lựa chọn chuyên sâu cho **dựng hình & âm thanh**:
1. **Format hình ảnh:** TradingView vector / Ảnh chụp app thật (`screenshot_spotlight`) / Thẻ kiến thức (`concept_cards`) / Kết hợp
2. **Góc nội dung & Tập sau (Open Loop):** Tự gợi ý 3 hướng sát đúng chủ đề bạn vừa nêu
3. **Đối tượng & Văn phong:** Người mới 35s / Chuyên sâu kỹ thuật / Cảnh báo mạnh High-Retention
4. **Chế độ giọng đọc:** Giọng thu âm thật 1 lượt (`faster-whisper`) / Giọng AI nữ (`Edge-TTS`) / Giọng AI nam (`Edge-TTS`)
5. **Tài sản minh họa (`XAUUSD` / `BTCUSDT` / `EURUSD`), `@handle` CTA & Dòng miễn trừ trách nhiệm**

*(Quy tắc chi tiết: [`guided_intake.md`](.claude/skills/tiktok-ai-video-studio/references/guided_intake.md))*

> Bạn chỉ cần trả lời siêu gọn kiểu **`1A, 2D, 3A, 4A, 5A, kênh @tenkenh`** (hoặc nhắn **`Mặc định`**), skill sẽ lập tức triển khai đúng 100% hướng bạn muốn!

---

## Chạy Thủ Công 1 Dòng Lệnh (Không Cần AI)

```bash
# Chạy bằng giọng AI miễn phí (Edge-TTS)
bash scripts/produce.sh projects/ut-bot-demo.json out/ut-bot-demo.mp4

# Chạy ghép giọng thu âm thật của bạn (1 file ghi âm liền mạch)
bash scripts/produce.sh projects/ut-bot-demo.json out/ut-bot-myvoice.mp4 /duong/dan/ghi_am.m4a

# Tạo trình phát HTML5 xem nhanh trên trình duyệt
python3 scripts/build_html_player.py out/ut-bot-demo.mp4 src/generated/active-project.json out/ut-bot-demo_player.html
```

---

## Cấu Trúc Dự Án

```text
├── CLAUDE.md                                     # Ngữ cảnh & quy tắc cốt lõi cho Claude Code
├── install-claude.sh                             # Cài global skill & lệnh /make-video cho Claude Code
├── .claude-plugin/plugin.json                    # Manifest chuẩn Claude Code Plugin
├── .claude/
│   ├── skills/tiktok-ai-video-studio/            # Skill tùy biến riêng cho Claude (SKILL.md + scripts + templates)
│   └── commands/make-video.md                    # Slash command /make-video
├── .agents/skills/tiktok-ai-video-studio/        # Skill chuẩn Antigravity
├── dist/tiktok-ai-video-studio-claude.zip        # Gói .zip upload lên Claude.ai / Claude Desktop
├── src/
│   ├── schema/videoSchema.ts                     # Zod schema cho 6 loại phân cảnh
│   └── components/                               # Thư viện Remotion UI (TradingView + Generic + Overlays)
├── scripts/
│   ├── generate_sfx_and_bgm.py                   # Tổng hợp 7 SFX + nhạc nền không bản quyền
│   ├── align_real_voice.py                       # Lọc ồn + Whisper alignment + tách cảnh tự động
│   ├── build_audio.py                            # Pipeline Edge-TTS & Real Voice + phụ đề highlight
│   ├── build_html_player.py                      # Tạo trình phát HTML5 tự chứa
│   └── produce.sh                                # Lệnh chạy trọn gói 1 bước
└── projects/                                     # Mẫu JSON kịch bản (TradingView & Kiến thức tổng quát)
```

---

## Mẫu Prompt Nhanh Cho Claude

- **TradingView + Giọng AI:**
  > `/make-video Hướng dẫn cài chỉ báo RSI Divergence trên TradingView điện thoại (XAUUSD 15m), tác giả TradingView, thông số Length 14, cảnh báo nhiễu khi đi ngang, video sau hướng dẫn lọc bằng EMA 200, kênh @tenkenhcuaban, giọng Edge-TTS nữ.`
- **TradingView + Giọng thu âm thật:**
  > `Dùng skill tiktok-ai-video-studio, viết giúp tôi kịch bản 8 câu (~35s) hướng dẫn cài SuperTrend trên TradingView điện thoại, kênh @tenkenhcuaban, chưa render vội để tôi tự ghi âm rồi gửi file .m4a lên.`
- **Video kiến thức dạng thẻ (`concept_cards`):**
  > `/make-video Video kiến thức 3 nguyên tắc quản lý vốn không cháy tài khoản dạng concept_cards, kênh @tenkenhcuaban, giọng Edge-TTS nam.`
