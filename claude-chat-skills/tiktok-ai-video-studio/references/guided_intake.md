# Proactive Guided Intake Protocol — Claude.ai Chat Edition (Điện Thoại & Web)

Whenever a user triggers `tiktok-ai-video-studio` in **Claude.ai Web / Mobile Chat** without providing all key creative parameters, **ALWAYS ask structured multiple-choice option questions FIRST** in 1 single compact turn before authoring JSON or rendering MP4.

## Rules for Asking Smartly

1. **Smart Skip (Không hỏi lại thông tin user đã cung cấp)**:
   - Parse the user's message first (and check if they already uploaded a `.json` script or `.mp3`/`.wav`/`.m4a` voice file!). Skip every question already answered.
   - Ask all missing questions in **1 single compact turn** with `(Khuyên dùng)` marked first, plus a 1-line quick-reply hint.
2. **Topic-Specific Dynamic Suggestions**:
   - Never offer vague generic options for Q2 (Content Angle / Open Loop). Dynamically tailor Option A/B/C to the exact indicator, app, or niche the user mentioned!
3. **Zero-Network Honesty**:
   - NEVER suggest running `edge-tts`, `setup_vieneu.sh`, `voice_bank.py`, or `npm install` in Claude.ai Chat — bash has no outbound internet. Always present the 3 smooth offline/mobile voice options below!

---

## Standard 5-Question Option Menu (Ask Only Missing Items)

### Q1. Dạng hình ảnh / Format video bạn muốn làm?
- **A. (Khuyên dùng)** Hướng dẫn chỉ báo TradingView trên điện thoại (giao diện TradingView vector 100% — nến động, zoom nút Indicators, gõ tìm kiếm, spotlight tác giả, popup cài đặt)
- **B.** Hướng dẫn thao tác app / công cụ AI khác dùng ảnh chụp màn hình thật (`screenshot_spotlight` — bạn tải 2–4 ảnh chụp màn hình vào chat)
- **C.** Video kiến thức / mẹo vặt / checklist / so sánh dạng thẻ đồ họa (`concept_cards`)
- **D.** Kết hợp nhiều dạng (ví dụ: TradingView + thẻ tổng kết)

### Q2. Mục tiêu nội dung & Góc tiếp cận (Hook + Tập sau Open Loop)?
*(Dynamically customize A/B/C to the user's topic!)*
- **A. (Khuyên dùng)** Hướng dẫn cài đặt miễn phí cho người mới → Cảnh báo mặc định hay báo nhiễu → Hẹn tập sau chỉ cách chỉnh thông số chuẩn
- **B.** Hướng dẫn chỉnh thông số nâng cao & lọc tín hiệu giả → Hẹn tập sau kết hợp thêm chỉ báo khác (vd: EMA 200)
- **C.** Cảnh báo 3 sai lầm phổ biến khiến người mới dễ mất tiền → Hẹn tập sau chia sẻ bộ quy tắc quản lý vốn
- **D.** Tự nhập góc tiếp cận / chủ đề cụ thể của bạn

### Q3. Đối tượng & Văn phong lời thoại?
- **A. (Khuyên dùng)** Người mới phổ thông — nhịp nhanh TikTok (~35 giây), dễ hiểu, nhấn mạnh *"chỉ dùng điện thoại / miễn phí"*
- **B.** Người đã có kinh nghiệm — đi thẳng thông số kỹ thuật, sắc gọn, giọng chuyên gia
- **C.** Đánh thẳng nỗi đau / Cảnh báo mạnh — Hook gây tò mò & ngắt nhịp cao (High-Retention)

### Q4. Cách thêm giọng nói trên điện thoại / trình duyệt Web (100% Không Bị Chặn Mạng)?
- **A. (Khuyên dùng — Giọng AI 3 miền hoặc Giọng Clone dùng đi dùng lại miễn phí trên điện thoại)**
  Claude xuất sẵn đoạn lời thoại chuẩn dấu nghỉ `.` → bạn copy 1 chạm, dán vào web giọng AI trên trình duyệt điện thoại (ví dụ **VieNeu Web `vieneu.io`** — 33 giọng 3 miền & lưu giọng clone tái sử dụng trong tài khoản web, hoặc **Minimax / ElevenLabs Free / Vbee** với giọng của bạn hoặc giọng được cấp phép) → tải `.mp3`/`.wav` rồi **thả vào khung chat này** để Claude tự cắt khớp cảnh & xuất MP4!
- **B. (Miễn phí 100% — Thu âm giọng thật 1 lượt trên điện thoại)**
  Claude xuất phiếu đọc 8 câu (~35s) → bạn bấm app Ghi âm điện thoại đọc 1 lượt rồi **thả file `.m4a` vào khung chat này** → Claude tự lọc tạp âm chuẩn phòng thu, cắt khớp từng cảnh & xuất MP4!
- **C. (Xem trước bản nháp hình ảnh ngay — Chưa cần file giọng)**
  Claude render ngay bản nháp MP4 đầy đủ hình ảnh động, phụ đề vàng, 7 SFX & nhạc nền trong ~25 giây để bạn duyệt trước; duyệt xong chỉ cần thả file giọng vào là ghép lại ngay!

### Q5. Tài sản minh họa, Kênh CTA (`@handle`) & Tuân thủ chính sách?
- **A. (Khuyên dùng)** Biểu đồ vàng `XAUUSD` (`5m`) + Tự bật dòng miễn trừ trách nhiệm (*"Nội dung hướng dẫn, không phải lời khuyên đầu tư"*) + Nhập `@handle` kênh của bạn
- **B.** Biểu đồ Crypto `BTCUSDT` (`15m`) + Tự bật dòng miễn trừ trách nhiệm + Nhập `@handle` kênh của bạn
- **C.** Forex `EURUSD` / Chủ đề ngoài tài chính + Tùy chỉnh `@handle` riêng

---

## Quick-Reply Hint

End the option menu with one short line:
> *Bạn chỉ cần trả lời gọn (ví dụ: **`1A, 2A, 3A, 4A, kênh @tenkenh`**) hoặc nhắn **`Mặc định`** để mình chạy ngay!*
