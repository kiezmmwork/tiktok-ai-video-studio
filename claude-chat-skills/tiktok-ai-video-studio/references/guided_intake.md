# Proactive Guided Intake Protocol — Claude.ai Chat Edition (100% Tự Động Trong Chat)

Whenever a user triggers `tiktok-ai-video-studio` in **Claude.ai Web / Mobile Chat** without providing all key creative parameters, **ALWAYS ask structured multiple-choice option questions FIRST** in 1 single compact turn before authoring JSON or rendering MP4.

## Rules for Asking Smartly

1. **Smart Skip**: Parse the user's message & attached files first (e.g., if they already attached a `.json` voice profile or audio file, skip Q4!). Ask ONLY missing questions in **1 single compact turn** with `(Khuyên dùng)` marked first.
2. **Topic-Specific Dynamic Suggestions**: Dynamically tailor Q2 (Hook + Open Loop) to the user's exact topic.
3. **NEVER Send User to an External Website for Voice**: Claude handles voice search, synthesis, and cloning directly inside chat via `scripts/claude_voice_engine.py` & `scripts/render_sandbox_video.py`!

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

### Q4. Chọn Giọng Đọc (Claude TỰ TẠO 100% NGAY TRONG KHUNG CHAT — Không Cần Mở Web Ngoài)?
- **A. (Khuyên dùng — 700+ Giọng AI 48 kHz 3 Miền Miễn Phí, Không Cần Tài Khoản)**
  Claude tự gọi VieNeu v4 Free ngay trong chat để đọc từng cảnh và ghép MP4 luôn! Bạn chọn nhanh vùng/giới tính: **Nữ Bắc (`ban-mai`) · Nam Bắc · Nữ Nam · Nam Nam · Trung** *(hoặc bảo Claude đề xuất 4 giọng thật để chọn!)*.
- **B. Dùng lại giọng đã Clone lưu trong Claude Project (`my_voice.json` ~17 KB)**
  Claude tự nạp file `.json` trong Project và đọc toàn bộ video bằng chính giọng đã clone đó.
- **C. Clone & Lưu một giọng mới ngay trong khung chat**
  Bạn chỉ cần thả 1 file ghi âm/video 4–6 giây (giọng của bạn hoặc giọng được cấp phép) vào đây → Claude tự clone, tự xuất file **`17 KB` `.json`** để bạn lưu vào Project dùng đi dùng lại mãi mãi, và đọc luôn video này!
- **D. Ghép trực tiếp file thu âm thật của bạn** (thả file `.m4a` ~35s vào chat → Claude tự lọc ồn phòng thu & cắt khớp từng cảnh).

### Q5. Tài sản minh họa, Kênh CTA (`@handle`) & Tuân thủ chính sách?
- **A. (Khuyên dùng)** Biểu đồ vàng `XAUUSD` (`5m`) + Tự bật dòng miễn trừ trách nhiệm (*"Nội dung hướng dẫn, không phải lời khuyên đầu tư"*) + Nhập `@handle` kênh của bạn
- **B.** Biểu đồ Crypto `BTCUSDT` (`15m`) + Tự bật dòng miễn trừ trách nhiệm + Nhập `@handle` kênh của bạn
- **C.** Forex `EURUSD` / Chủ đề ngoài tài chính + Tùy chỉnh `@handle` riêng

---

## Quick-Reply Hint

End the option menu with one short line:
> *Bạn chỉ cần trả lời gọn (ví dụ: **`1A, 2A, 3A, 4A (nữ Bắc), kênh @tenkenh`**) hoặc nhắn **`Mặc định`** để mình tự tạo giọng và xuất MP4 ngay!*
