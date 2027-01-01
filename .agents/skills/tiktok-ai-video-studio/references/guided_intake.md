# Proactive Guided Intake Protocol (Hỏi Chủ Động Dạng Chọn Gợi Ý)

Whenever a user triggers `tiktok-script-research` or `tiktok-ai-video-studio` (or `/research-script`, `/make-video`) without providing all key creative parameters, **ALWAYS ask structured multiple-choice option questions FIRST before drafting JSON or rendering video**.

## Rules for Asking Smartly

1. **Smart Skip (Không hỏi lại thông tin user đã cung cấp)**:
   - Parse the user's prompt first. If they already specified topic, voice mode, format, or `@handle`, **skip those questions** and only ask the missing ones.
   - If the user already passed a complete `projects/<slug>.json` path AND a voice option, skip intake and execute directly.
   - Ask all missing questions in **1 single compact turn** (typically 2–5 questions, never split across 5 separate back-and-forth turns).
2. **Tool Selection by Platform**:
   - **Claude Code**: Prefer the built-in interactive `AskUserQuestion` tool (multiple-choice picker) when available; otherwise output a clean numbered A/B/C menu in chat so the user can reply quickly (e.g. `1A, 2A, 3B, @kenhcuatoi`).
   - **Claude.ai / Claude Desktop**: Output a crisp numbered A/B/C option menu with `(Khuyên dùng)` marked first, plus a 1-line quick-reply example.
   - **Antigravity**: Use the interactive `ask_question` tool with `(Recommended)` on the first option.
3. **Topic-Specific Dynamic Suggestions**:
   - Never offer vague generic options for Content Angle / Open Loop. Dynamically tailor Option A/B/C to the exact indicator, app, or niche the user mentioned!

---

## Standard 5-Question Option Menu (Ask Only Missing Items)

### Q1. Dạng hình ảnh / Format video bạn muốn làm?
- **A. (Khuyên dùng)** Hướng dẫn chỉ báo TradingView trên điện thoại (giao diện TradingView vector 100% — nến động, gõ tìm kiếm, spotlight tác giả, popup cài đặt)
- **B.** Hướng dẫn thao tác app / công cụ AI khác dùng ảnh chụp màn hình thật (`screenshot_spotlight` — bạn sẽ gửi 2–4 ảnh)
- **C.** Video kiến thức / mẹo vặt / checklist / so sánh dạng thẻ đồ họa (`concept_cards`)
- **D.** Kết hợp nhiều dạng (ví dụ: TradingView + thẻ tổng kết)

### Q2. Mục tiêu nội dung & Góc tiếp cận (Hook + Tập sau Open Loop)?
*(Dynamically customize A/B/C to the user's topic! Example if user says "chỉ báo RSI" or "chỉ báo giao dịch vàng":)*
- **A. (Khuyên dùng)** Hướng dẫn cài đặt miễn phí cho người mới → Cảnh báo mặc định hay báo nhiễu → Hẹn tập sau chỉ cách chỉnh thông số chuẩn
- **B.** Hướng dẫn chỉnh thông số nâng cao & lọc tín hiệu giả → Hẹn tập sau kết hợp thêm chỉ báo khác (vd: EMA 200)
- **C.** Cảnh báo 3 sai lầm phổ biến khiến người mới dễ mất tiền → Hẹn tập sau chia sẻ bộ quy tắc quản lý vốn
- **D.** Tự nhập góc tiếp cận / chủ đề cụ thể của bạn (hoặc gửi 1 link TikTok/Shorts tham khảo để bóc tách)

### Q3. Đối tượng & Văn phong lời thoại?
- **A. (Khuyên dùng)** Người mới phổ thông — nhịp nhanh TikTok (~35 giây), dễ hiểu, đánh mạnh yếu tố *"chỉ dùng điện thoại / miễn phí"*
- **B.** Người đã có kinh nghiệm — đi thẳng thông số kỹ thuật, sắc gọn, giọng chuyên gia
- **C.** Đánh thẳng nỗi đau / Cảnh báo mạnh — Hook gây tò mò & ngắt nhịp cao (High-Retention)

### Q4. Chọn Giọng Đọc & Kho Giọng (Offline 48 kHz — Không Bao Giờ Bị Chặn Mạng)?
*(Before asking Q4, run `python3 scripts/voice_bank.py suggest` if installed so you can show the user's real saved cloned voices right inside Option A!)*
- **A. (Khuyên dùng nếu đã có)** **Dùng giọng đã clone lưu sẵn trong Kho Giọng** (`~/.tiktok-voice-bank/voices/<id>.json` — tái sử dụng mãi mãi, ~2s/cảnh trên CPU)
- **B. (Khuyên dùng nếu làm lần đầu)** **Chọn từ 33 giọng AI 48 kHz Offline 3 miền (`VieNeu-TTS-Rust`)** — tự chọn Nam/Nữ theo vùng miền:
  - *Bắc:* Nữ `truc_ly` (tự nhiên), `mai_anh` (tin tức) · Nam `hai_dang`, `thien_minh` (kể chuyện)
  - *Nam:* Nữ `thuy_dung`, `kim_oanh` · Nam `gia_huy`, `minh_triet`
  - *Trung:* Nam `quang_son` · Nữ `ngoc_tran`
- **C.** **Clone & Lưu một giọng mới vĩnh viễn vào Kho Giọng** — bạn gửi 1 file audio/video (3.5–5 giây giọng rõ của bạn hoặc giọng được cấp phép) → tự chấm điểm **SECS** → lưu lại thành file ~17 KB để dùng đi dùng lại cho mọi video sau
- **D.** **Ghép trực tiếp file thu âm thật của bạn** (đọc 1 lượt ~35s → `faster-whisper` tự cắt khớp từng cảnh)
- **E.** **Edge-TTS Online** (dùng khi làm video **tiếng Anh thuần** hoặc chưa tải model VieNeu offline)

### Q5. Tài sản minh họa, Kênh CTA (`@handle`) & Tuân thủ chính sách?
- **A. (Khuyên dùng)** Dùng biểu đồ vàng `XAUUSD` (khung `5m`) + Tự bật dòng miễn trừ trách nhiệm (*"Nội dung hướng dẫn, không phải lời khuyên đầu tư"*) + Nhập `@handle` kênh của bạn
- **B.** Dùng biểu đồ Crypto `BTCUSDT` (khung `15m`) + Tự bật dòng miễn trừ trách nhiệm + Nhập `@handle` kênh của bạn
- **C.** Dùng Forex `EURUSD` / Mã khác + Tùy chỉnh `@handle` riêng

---

## Quick-Reply Hint for Chat UIs (Claude.ai / Terminal)

End the option menu with one short line:
> *Bạn chỉ cần chọn nhanh (ví dụ: **`1A, 2A, 3A, 4B, kênh @tenkenh`**) hoặc bấm **`Mặc định`** để mình chạy ngay theo các lựa chọn khuyên dùng!*
