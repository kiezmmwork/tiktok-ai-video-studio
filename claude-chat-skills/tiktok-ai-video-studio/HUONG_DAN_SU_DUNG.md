# Hướng Dẫn Sử Dụng `tiktok-ai-video-studio` Trên Claude.ai Chat (Điện Thoại / Web — Không Cần Máy Tính)

Bản skill này được tối ưu **100% riêng cho Claude.ai Chat (trình duyệt web & app điện thoại)**:
- **Không cần máy tính, không cần gõ dòng lệnh terminal, không bao giờ bị lỗi chặn mạng `edge-tts` hay `npm install`!**
- Chạy hoàn toàn bằng **Python + Pillow + FFmpeg** sẵn có trong hộp cát Claude.ai, đã **nhúng sẵn font tiếng Việt `BeVietnamPro`** và **7 hiệu ứng SFX + nhạc nền không bản quyền**.

---

## Cách Làm 1 Video Hoàn Chỉnh Ngay Trên Điện Thoại (3 Bước)

### Bước 1: Nhắn ngắn gọn yêu cầu vào Claude.ai Chat
Ví dụ:
> *"Dùng skill `tiktok-ai-video-studio` làm video hướng dẫn cài chỉ báo RSI trên TradingView điện thoại."*

Claude sẽ **chủ động hỏi chọn nhanh 1 lượt** (Format · Góc nội dung & Tập sau · Văn phong · Cách thêm giọng · Kênh `@handle`). Bạn chỉ cần nhắn gọn kiểu: **`1A, 2A, 3A, 4A, kênh @tenkenh`**.

### Bước 2: Lấy giọng nói (3 cách miễn phí 100% không bao giờ bị chặn)

* **Cách A — Giọng AI 48 kHz hoặc Giọng Clone lưu tái sử dụng trên điện thoại (Khuyên dùng):**
  1. Claude xuất sẵn **đoạn kịch bản chuẩn dấu nghỉ** để bạn copy 1 chạm.
  2. Mở trình duyệt điện thoại vào web tạo giọng miễn phí hỗ trợ tiếng Việt & lưu giọng clone (ví dụ **VieNeu Web `vieneu.io`** — có 33 giọng 3 miền & lưu giọng clone trong tài khoản để dùng lại mọi video sau, hoặc **Minimax / ElevenLabs Free / Vbee**).
  3. Dán kịch bản → chọn giọng AI nam/nữ hoặc **giọng đã clone lưu sẵn trên web** → tải file `.mp3`/`.wav` về điện thoại → **đính kèm thẳng vào khung chat Claude.ai**!
* **Cách B — Giọng thu âm thật của chính bạn (Miễn phí 100%, độ tin cậy cao nhất):**
  1. Mở app **Ghi âm (Voice Memos)** trên điện thoại, đọc 1 lèo 8 câu (~35 giây, nghỉ nhẹ ~0.3s giữa mỗi câu).
  2. Đính kèm file `.m4a`/`.mp3` vào khung chat Claude.ai — hệ thống tự lọc ồn phòng thu & tự cắt khớp 8 phân cảnh!
* **Cách C — Render bản nháp hình ảnh + nhạc + 7 SFX trước:**
  1. Nhắn *"Render trước bản nháp chưa cần giọng"* → Claude xuất ngay file MP4 sau ~25 giây để bạn duyệt trước, lúc nào có file giọng chỉ cần thả vào chat là ghép lại ngay!

### Bước 3: Tải file MP4 về điện thoại & Đăng TikTok / Reels / Shorts
Claude tự chạy `render_sandbox_video.py` trong hộp cát (chỉ ~25–30 giây) và trả trực tiếp **file `.mp4` (9:16, có đầy đủ giọng + phụ đề tô vàng + 7 SFX + nhạc nền + pháo giấy)** để bạn bấm tải ngay về điện thoại!
