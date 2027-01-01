# TikTok AI Video Studio — Skill cho Claude & Antigravity

Hệ thống tự động hóa hoàn toàn việc sản xuất video dọc **9:16 (`1080×1920`, 30fps, H.264)** cho **TikTok / Reels / YouTube Shorts** bằng **Remotion + Edge-TTS / Giọng thu âm thật (`faster-whisper`) + SFX/BGM tự tổng hợp + Trình phát HTML5**.

Được đóng gói chuẩn tương thích cả **Claude Code**, **Claude.ai / Claude Desktop** và **Antigravity**.

---

## Tính Năng Nổi Bật

- **Giao diện Vector 100% sắc nét (Remotion + React):**
  - 4 scene chuyên biệt cho hướng dẫn **TradingView trên điện thoại** (`tv_chart_pan`, `tv_indicator_search`, `tv_search_results`, `tv_indicator_settings`) — nến động, zoom spotlight nút `Indicators` / `Unnamed Save`, gõ tìm kiếm, khung đỏ cảnh báo trùng tên, spotlight xanh lá chọn tác giả, bảng cài đặt vector, hiệu ứng rung/chớp cảnh báo và End Card pháo giấy.
  - 2 scene mở rộng cho **mọi ngách nội dung khác**: `screenshot_spotlight` (zoom + khoanh sáng ảnh chụp màn hình bất kỳ app/website nào) và `concept_cards` (video kiến thức, mẹo vặt, checklist, so sánh).
- **2 Chế Độ Giọng Đọc Miễn Phí 100%:**
  1. **Giọng thu âm thật (Auto-Sync bằng `faster-whisper`):** Bạn chỉ cần đọc 1 lượt ~35 giây trên điện thoại (`.m4a`, `.mp3`, `.wav`, `.mp4`), hệ thống tự lọc tạp âm, chuẩn hóa âm thanh phòng thu (`EQ + Compressor + Loudnorm`), tự tách chuẩn ranh giới từng cảnh và khớp phụ đề.
  2. **Giọng AI tiếng Việt (`edge-tts`):** Miễn phí không cần API key (`vi-VN-HoaiMyNeural` nữ / `vi-VN-NamMinhNeural` nam), tự cắt khoảng lặng, tự phiên âm thuật ngữ tiếng Anh (*TradingView, UT Bot, QuantNomad...*) trong khi phụ đề vẫn giữ đúng chính tả.
- **Âm Thanh Không Bản Quyền:** Tự tổng hợp 7 hiệu ứng SFX (`whoosh`, `pop`, `confetti`, `typing`, `alert`, `impact`, `click`) và nhạc nền instrumental lặp mượt.
- **Trình Phát HTML5 Tự Chứa:** Xuất file `.html` mở xem trực tiếp có tiếng, nhảy nhanh từng phân cảnh và nút tải MP4.

---

## Cài Đặt & Sử Dụng Với Claude

### Cách 1: Dùng trực tiếp trong Claude Code (Khuyên dùng)

```bash
git clone https://github.com/kiezmmwork/tiktok-ai-video-studio.git ai-video-studio
cd ai-video-studio

# 1. Cài đặt công cụ nền (macOS: brew install ffmpeg | Ubuntu: sudo apt-get install -y ffmpeg)
python3 -m pip install edge-tts numpy scipy faster-whisper yt-dlp
npm install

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

Bạn **không cần phải nhớ hay gõ dài dòng tất cả thông số mỗi lần làm video**. Chỉ cần gõ rất ngắn, ví dụ:

```text
/make-video làm video về chỉ báo RSI
```
hoặc
```text
/research-script lên ý tưởng video trade vàng cho người mới
```

Cả 2 skill (`tiktok-script-research` và `tiktok-ai-video-studio`) sẽ **tự động kiểm tra thông tin còn thiếu** và chủ động hỏi bạn trong **1 lượt duy nhất dưới dạng trắc nghiệm chọn nhanh** (dùng `AskUserQuestion` trên Claude Code, `ask_question` trên Antigravity, hoặc danh sách `A / B / C` trên Claude.ai — có sẵn nhãn `(Khuyên dùng)`):

1. **Dạng hình ảnh / Format video:** `A. TradingView vector` · `B. Ảnh chụp app thật` · `C. Thẻ kiến thức` · `D. Kết hợp`
2. **Góc tiếp cận & Tập sau (Open Loop):** Tự gợi ý 3 hướng sát đúng chủ đề bạn vừa nêu (ví dụ: *Cài đặt cơ bản → Tập sau chỉnh thông số* / *Lọc nhiễu nâng cao* / *Cảnh báo 3 lỗi sai*)
3. **Đối tượng & Văn phong:** `A. Người mới 35s` · `B. Chuyên sâu kỹ thuật` · `C. Cảnh báo mạnh High-Retention`
4. **Chế độ giọng đọc:** `A. Giọng thu âm thật 1 lượt (Whisper)` · `B. Giọng AI nữ (Edge-TTS)` · `C. Giọng AI nam (Edge-TTS)`
5. **Tài sản minh họa & Kênh CTA (`@handle`):** `XAUUSD` / `BTCUSDT` / `EURUSD` + dòng miễn trừ trách nhiệm tự động

> Bạn chỉ cần trả lời siêu gọn kiểu **`1A, 2A, 3A, 4A, kênh @tenkenh`** (hoặc nhắn **`Mặc định`**), skill sẽ lập tức triển khai đúng 100% ý bạn mà không bao giờ hỏi lại thông tin bạn đã nêu từ đầu. Xem quy tắc chi tiết tại [`references/guided_intake.md`](.claude/skills/tiktok-ai-video-studio/references/guided_intake.md).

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
