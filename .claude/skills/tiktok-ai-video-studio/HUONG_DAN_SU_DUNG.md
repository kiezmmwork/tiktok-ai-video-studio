# Hướng Dẫn Sử Dụng Skill `tiktok-ai-video-studio` (Sản Xuất Video 9:16 Tự Động)

File hướng dẫn này đi kèm trực tiếp trong gói skill **`tiktok-ai-video-studio`**, hướng dẫn toàn bộ quy trình biến kịch bản (`projects/<slug>.json` hoặc 1 dòng ý tưởng ngắn) thành video dọc **1080×1920 (30fps, H.264 MP4)** hoàn chỉnh kèm **Trình phát HTML5** xem có tiếng & tải về ngay.

---

## 1. Quy Trình Sản Xuất 5 Bước

```text
[0. Chủ động hỏi gợi ý chọn nhanh (nếu thiếu thông số)]
        │
        ▼
[1. Đầu vào: projects/<slug>.json (từ /research-script hoặc tự soạn)]
        │
        ▼
[2. Giọng đọc — Chọn 1 trong 2 nhánh miễn phí 100%]
        ├── A. Giọng thu âm thật (1 file .m4a/.mp3) → FFmpeg lọc ồn + faster-whisper tự tách cảnh
        └── B. Giọng AI tiếng Việt (Edge-TTS Nữ/Nam) → Tự phiên âm từ tiếng Anh + cắt khoảng lặng 1.14x
        │
        ▼
[3. Đồng bộ phụ đề 3–6 từ tô vàng từ khóa + 7 SFX + Nhạc nền không bản quyền]
        │
        ▼
[4. Render Remotion Vector 1080×1920 (6 loại scene: TradingView, Ảnh App thật, Thẻ kiến thức)]
        │
        ▼
[5. Thành phẩm: out/<slug>.mp4 (HD sẵn đăng) + out/<slug>_player.html (xem & tải)]
```

---

## 2. Cơ Chế Chủ Động Hỏi Gợi Ý Chọn Nhanh

Chỉ cần gõ rất ngắn (ví dụ: `/make-video làm video về chỉ báo RSI`), skill sẽ tự lọc những gì bạn đã nói và **hỏi phần còn thiếu trong 1 lượt trắc nghiệm duy nhất**:

1. **Format hình ảnh:** `A. TradingView vector` · `B. Ảnh chụp app thật (screenshot_spotlight)` · `C. Thẻ kiến thức (concept_cards)` · `D. Kết hợp`
2. **Góc nội dung & Tập sau (Open Loop):** Tự đề xuất 3 hướng sát đúng chủ đề bạn vừa nêu
3. **Đối tượng & Văn phong:** `A. Người mới 35s` · `B. Chuyên sâu kỹ thuật` · `C. Cảnh báo mạnh High-Retention`
4. **Chế độ giọng đọc:** `A. Giọng thu âm thật 1 lượt (Whisper)` · `B. Giọng AI nữ (Edge-TTS)` · `C. Giọng AI nam (Edge-TTS)`
5. **Tài sản minh họa (`XAUUSD` / `BTCUSDT` / `EURUSD`), `@handle` CTA & Dòng miễn trừ trách nhiệm**

> Trả lời siêu gọn kiểu **`1A, 2A, 3A, 4A, kênh @tenkenh`** hoặc nhắn **`Mặc định`**.

---

## 3. Input Cần Chuẩn Bị Theo Từng Chế Độ

| Chế độ | Input cần có |
| :--- | :--- |
| **Chạy nhanh 1 chạm (Giọng AI)** | Chủ đề video + `@handle` (hoặc file `projects/<slug>.json` có sẵn từ `/research-script`) |
| **Ghép giọng thu âm thật** | 1 file ghi âm điện thoại `.m4a` / `.mp3` / `.wav` / `.mp4` đọc liền mạch phiếu lời thoại (~35s) |
| **Hướng dẫn App khác (`screenshot_spotlight`)** | 2–4 ảnh chụp màn hình điện thoại (`.png`/`.jpg`) kèm ghi chú nút cần khoanh sáng |
| **Video kiến thức (`concept_cards`)** | 3–5 ý chính ngắn gọn (tiêu đề + mô tả 1 dòng) |

---

## 4. Mẫu Prompt Copy-Paste Dùng Ngay

**Mẫu 1 — Nối trực tiếp từ file JSON đã qua QC + Giọng thu âm thật:**
```text
/make-video projects/supertrend-ep1.json --voice /duong/dan/ghi_am_cua_toi.m4a
```

**Mẫu 2 — Tạo nhanh từ đầu (để skill tự hỏi gợi ý chọn nhanh):**
```text
/make-video làm video hướng dẫn chỉ báo RSI trên TradingView điện thoại
```

**Mẫu 3 — Tạo video kiến thức dạng thẻ đồ họa (`concept_cards`) bằng giọng AI nam:**
```text
Dùng skill tiktok-ai-video-studio tạo video concept_cards về 3 nguyên tắc quản lý vốn cho người mới, kênh @tenkenhcuaban, giọng Edge-TTS nam, xuất luôn trình phát HTML5.
```

---

## 5. Lệnh Chạy Trực Tiếp Trong Terminal

```bash
# 1. Cài đặt nhanh toàn bộ skill cho Claude Code (chạy 1 lần)
bash install-claude.sh

# 2. Chạy sản xuất video bằng giọng AI miễn phí (Edge-TTS)
bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4

# 3. Chạy sản xuất video ghép giọng thu âm thật (tự lọc ồn + Whisper tách cảnh)
bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 /duong/dan/ghi_am.m4a

# 4. Tạo trình phát HTML5 tự chứa để xem có tiếng & tải MP4
python3 scripts/build_html_player.py out/<slug>.mp4 src/generated/active-project.json out/<slug>_player.html
```
