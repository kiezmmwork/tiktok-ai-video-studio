# Proactive Guided Intake Protocol — Claude.ai Chat Edition (Hỏi Chủ Động + Casting Giọng AI Chi Tiết)

Whenever a user triggers `tiktok-ai-video-studio` in **Claude.ai Web / Mobile Chat** without providing all key creative parameters, **ALWAYS ask structured multiple-choice option questions FIRST** in 1 single compact turn before authoring JSON or rendering MP4.

## Rules for Asking Smartly

1. **Smart Skip**: Parse the user's message & attached files first (e.g., if they already attached a `.json` voice profile or specified *"giọng nữ miền Nam nhẹ nhàng"*, skip the already-answered sub-items!). Ask ONLY missing items in **1 compact turn** with `(Khuyên dùng)` marked first.
2. **Mandatory Detailed Voice Casting When Using AI Voice**:
   - Whenever the user chooses AI voice (or hasn't specified gender + region + tone style yet), **ALWAYS ask the full Voice Casting options below** (Giới tính · Vùng miền · Phong cách giọng · Tốc độ đọc) so Claude picks the EXACT voice persona they want instead of guessing!
   - Then run `python3 scripts/claude_voice_engine.py cast --gender <...> --region <...> --style <...>` to propose 3–4 real 48 kHz voices matching their choice (and offer an optional 4s `preview-cloud` audio sample before rendering!).
3. **NEVER Send User to an External Website for Voice**: Claude handles voice casting, preview, synthesis, and cloning directly inside chat!

---

## Standard 5-Question Option Menu (Ask Only Missing Items)

### Q1. Dạng hình ảnh / Format video bạn muốn làm?
- **A. (Khuyên dùng)** Hướng dẫn chỉ báo TradingView trên điện thoại (vector 100% — nến động, zoom nút Indicators, gõ tìm kiếm, spotlight tác giả, popup cài đặt)
- **B.** Hướng dẫn thao tác app / công cụ AI khác dùng ảnh chụp màn hình thật (`screenshot_spotlight` — bạn tải 2–4 ảnh vào chat)
- **C.** Video kiến thức / mẹo vặt / checklist / so sánh dạng thẻ đồ họa (`concept_cards`)
- **D.** Kết hợp nhiều dạng (ví dụ: TradingView + thẻ tổng kết)

### Q2. Mục tiêu nội dung & Góc tiếp cận (Hook + Tập sau Open Loop)?
*(Tự biến tấu A/B/C sát đúng chủ đề user vừa nêu!)*
- **A. (Khuyên dùng)** Hướng dẫn cài đặt miễn phí cho người mới → Cảnh báo mặc định hay báo nhiễu → Hẹn tập sau chỉ cách chỉnh thông số chuẩn
- **B.** Hướng dẫn chỉnh thông số nâng cao & lọc tín hiệu giả → Hẹn tập sau kết hợp thêm chỉ báo khác (vd: EMA 200)
- **C.** Cảnh báo 3 sai lầm phổ biến khiến người mới dễ mất tiền → Hẹn tập sau chia sẻ bộ quy tắc quản lý vốn
- **D.** Tự nhập góc tiếp cận / chủ đề cụ thể của bạn

### Q3. Đối tượng & Văn phong lời thoại (Chống AI Slop — 100% Văn Nói Tự Nhiên)?
- **A. (Khuyên dùng)** Người mới phổ thông — nhịp nhanh TikTok (~35 giây), câu ngắn dứt khoát có nhấn nhá, dễ hiểu
- **B.** Chuyên gia thực chiến — đi thẳng số liệu & thông số kỹ thuật, sắc gọn, không dài dòng
- **C.** Đánh thẳng nỗi đau / Cảnh báo mạnh — Hook gây tò mò, ngắt nhịp mạnh ở điểm cảnh báo

### Q4. Nguồn Giọng Đọc & Casting Chi Tiết Giọng AI (Claude TỰ LÀM 100% TRONG CHAT)?
*(Trước khi hỏi Q4, chạy ngầm `python3 scripts/claude_voice_engine.py bank-list` để nếu user đã có Bộ Giọng Clone `.json` trong Project thì hiện tên thật ngay ở mục B!)*

**Bước 4.1 — Chọn nguồn giọng:**
- **A. (Khuyên dùng)** **Giọng AI 48 kHz Miễn Phí (700+ giọng VieNeu v4 — Không cần tài khoản)** → *chọn tiếp gu giọng ở Bước 4.2 bên dưới!*
- **B.** **Dùng lại giọng trong "Bộ Giọng Clone" đã lưu ở Claude Project (`*.json` ~17 KB)**
- **C.** **Tạo Giọng Clone Mới & Nghe Thử So Sánh A/B Ngay Trong Chat** (bạn thả 1 clip 4–6 giây giọng bạn/giọng được cấp phép → Claude xuất trình nghe thử A/B + điểm SECS + file `17 KB` để duyệt trước)
- **D.** **Ghép trực tiếp file thu âm thật của bạn** (thả file `.m4a` ~35s vào chat)

**Bước 4.2 — Nếu chọn Giọng AI (Mục A), chọn nhanh gu giọng bạn muốn (để Claude lọc đúng giọng thật từ 700+ giọng):**
1. **Giới tính:** `Nam` · `Nữ (Khuyên dùng cho tutorial)`
2. **Vùng miền:** `Miền Bắc` · `Miền Nam` · `Miền Trung`
3. **Phong cách & Sắc thái giọng (Chọn 1 hoặc kết hợp):**
   - `1. (Khuyên dùng) Tin tức – rõ ràng, dứt khoát` *(hợp hướng dẫn app / TradingView / tài chính)*
   - `2. Nhẹ nhàng – gần gũi, dễ nghe` *(hợp chia sẻ kinh nghiệm, mẹo sống, tâm sự)*
   - `3. Trầm ấm – điềm đạm, chuyên gia` *(hợp phân tích sâu, đầu tư, triết lý)*
   - `4. Vui nhộn – hoạt ngôn, năng lượng TikToker` *(hợp review nhanh, bắt trend, giải trí)*
   - `5. Kể chuyện – truyền cảm, có chiều sâu` *(hợp storytelling, bài học, case study)*
   - `6. Mạnh mẽ – sắc bén, cảnh báo cao` *(hợp bóc phốt sai lầm, cảnh báo rủi ro)*
4. **Tốc độ nền (tự động biến thiên tăng/giảm từng cảnh để chống đều đều!):**
   - `Nhanh TikTok (1.10x)` · `Chuẩn tự nhiên (1.05x — Khuyên dùng)` · `Chậm sâu lắng (0.96x)`
5. **Nghe thử trước khi dựng video?**
   - `Nghe thử 4 giây 1–2 giọng rồi mới xuất MP4` *(hoặc `Xuất luôn theo giọng khớp nhất`)*

### Q5. Tài sản minh họa, Kênh CTA (`@handle`) & Tuân thủ chính sách?
- **A. (Khuyên dùng)** Biểu đồ vàng `XAUUSD` (`5m`) + Tự bật dòng miễn trừ trách nhiệm (*"Nội dung hướng dẫn, không phải lời khuyên đầu tư"*) + Nhập `@handle` kênh của bạn
- **B.** Biểu đồ Crypto `BTCUSDT` (`15m`) + Tự bật dòng miễn trừ trách nhiệm + Nhập `@handle` kênh của bạn
- **C.** Forex `EURUSD` / Chủ đề ngoài tài chính + Tùy chỉnh `@handle` riêng

---

## Quick-Reply Hint

End the option menu with one short line:
> *Bạn chỉ cần chọn siêu gọn (ví dụ: **`1A, 2A, 3A, 4A (Nữ Bắc – nhẹ nhàng – tốc độ chuẩn – nghe thử trước), kênh @tenkenh`**) hoặc nhắn **`Mặc định`** để mình chạy ngay!*
