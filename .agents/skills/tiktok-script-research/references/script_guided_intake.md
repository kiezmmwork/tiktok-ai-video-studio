# Script Research Guided Intake Protocol (Hỏi Chủ Động Chuyên Biệt Cho Tạo Kịch Bản)

Whenever the user invokes `tiktok-script-research` or `/research-script` without specifying their full editorial direction, **ALWAYS ask structured multiple-choice questions tailored specifically to Research & Scriptwriting FIRST** before writing the script or JSON.

## Smart Rules
1. **Smart Skip**: Extract every detail already stated in the user's prompt (e.g., if they already pasted a TikTok URL, skip Q1!). Never re-ask answered items.
2. **One Compact Turn**: Ask only missing items together in **1 single turn** (use `AskUserQuestion` in Claude Code, `ask_question` in Antigravity, or a clean numbered A/B/C list in Claude.ai chat).
3. **2-Step Creative Control**: When the user starts from a broad niche (Q1=A) or asks for Hook options (Q2=D), present the ranked topic/Hook options as a quick selection list BEFORE locking the final `projects/<slug>.json`.

---

## 5-Question Guided Intake Menu (Dedicated to Script Research & Writing)

### Q1. Nguồn khởi đầu & Mục tiêu nghiên cứu kịch bản?
- **A. (Khuyên dùng)** Khai thác chủ đề mới theo ngách/từ khóa → đề xuất **5 ý tưởng tiềm năng nhất** (kèm góc Hook & tập sau) để bạn chọn 1 ý viết chi tiết
- **B.** Bóc tách **1 link video đối thủ** (TikTok / YouTube Shorts) bằng `analyze_reference.py` → phân tích vì sao video đó giữ chân tốt và viết lại phiên bản mới hay hơn, không trùng lặp
- **C.** Lập **chuỗi Series nối đuôi (3–5 tập Open Loop)** → Tập 1 cài đặt → Tập 2 chỉnh thông số → Tập 3 lọc nhiễu → Tập 4 quản lý vốn
- **D.** Đã chốt sẵn 1 chủ đề cụ thể (tên chỉ báo / app / kiến thức) → kiểm chứng thông tin (fact-check) và viết thẳng kịch bản chi tiết

### Q2. Góc mở đầu Hook (2 giây đầu quyết định tỷ lệ xem hết)?
- **A. (Khuyên dùng)** **Nỗi đau + Tiện lợi miễn phí** (*"Nếu chỉ có điện thoại để..., bạn vẫn dùng được... miễn phí..."*)
- **B.** **Cảnh báo sai lầm / Đảo ngược niềm tin** (*"90% người mới mất tiền vì bỏ qua bước này..."*)
- **C.** **Bóc sự thật / Giải quyết bế tắc** (*"Tại sao cài chỉ báo X xong vào lệnh vẫn toàn dính SL?"*)
- **D.** **Viết sẵn cả 3 phương án Hook** cho cùng chủ đề để bạn chọn câu ưng nhất trước khi chốt kịch bản

### Q3. Mục tiêu chuyển đổi của kịch bản (Goal & CTA cuối video)?
- **A. (Khuyên dùng)** **Kéo Follow bằng vòng lặp mở (Open Loop Series)** — cuối video nêu nhược điểm mặc định và hẹn giải quyết ở tập sau (*"Theo dõi @handle để xem tập sau"*)
- **B.** **Kéo Comment / Tương tác** — gợi mở người xem bình luận từ khóa để nhận thông số/checklist
- **C.** **Kéo Lưu video (Save) / Chia sẻ** — cấu trúc bước làm hoặc checklist cô đọng khiến người xem phải bấm Lưu

### Q4. Độ dài & Nhịp độ kịch bản?
- **A. (Khuyên dùng)** **Chuẩn viral 30–38 giây** (~110–155 từ tiếng Việt, 6–8 phân cảnh nhịp nhanh)
- **B.** **Siêu ngắn bắt trend 15–25 giây** (~65–100 từ, 4–5 phân cảnh dồn dập)
- **C.** **Giải thích chuyên sâu 45–60 giây** (~170–220 từ, hướng dẫn kỹ từng bước)

### Q5. Mức độ bàn giao & Kênh áp dụng?
- **A. (Khuyên dùng)** Xuất trọn bộ nối thẳng sang làm video: **Brief nghiên cứu + `projects/<slug>.json` chuẩn QC (`validate_script.py`) + Phiếu thu âm giọng thật 1 lượt (`*_recording_sheet.md`)**
- **B.** Chỉ xuất **bản thảo lời thoại 8 câu (text)** để bạn góp ý chỉnh câu chữ trước — duyệt xong mới đóng gói sang `projects/<slug>.json`
*(Kèm tên kênh `@handle` của bạn; tự động thêm disclaimer an toàn chính sách TikTok nếu thuộc ngách tài chính/trading).*

---

## Quick-Reply Hint (for Claude.ai / Terminal)
> *Bạn chỉ cần chọn nhanh (ví dụ: **`1A, 2D, 3A, 4A, 5A, kênh @tenkenh`**) hoặc nhắn **`Mặc định`** để mình chạy ngay theo các lựa chọn khuyên dùng!*
