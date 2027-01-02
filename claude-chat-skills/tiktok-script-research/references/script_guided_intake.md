# Script Research Guided Intake Protocol — Claude.ai Chat Edition (Điện Thoại & Web)

Whenever the user invokes `tiktok-script-research` in **Claude.ai Web / Mobile Chat** without specifying their full editorial direction, **ALWAYS ask structured multiple-choice questions tailored specifically to Research & Scriptwriting FIRST** before writing the script or JSON.

## Smart Rules
1. **Smart Skip**: Extract every detail already stated in the user's prompt (e.g., if they already pasted a TikTok URL, transcript, or notes, skip Q1!). Never re-ask answered items.
2. **One Compact Turn**: Ask only missing items together in **1 single compact turn** using a clean numbered A/B/C list with `(Khuyên dùng)` marked first.
3. **2-Step Creative Control**: ALWAYS output the Markdown Research Approval Report (with Fact-Check URLs + 3 mandatory Hook options) and **STOP for the user to pick Hook 1/2/3** before compiling `projects/<slug>.json`.
4. **Zero-Network-Bash Rule**: Use Claude.ai's built-in **Web Search** for live research/fact-checking; NEVER run `curl` or `yt-dlp` inside bash.

---

## 5-Question Guided Intake Menu (Dedicated to Script Research & Writing)

### Q1. Nguồn khởi đầu & Mục tiêu nghiên cứu kịch bản?
- **A. (Khuyên dùng)** Khai thác chủ đề mới theo ngách/từ khóa (dùng Web Search xác minh thông số & URL nguồn thật) → đề xuất **5 ý tưởng tiềm năng nhất** hoặc viết Báo cáo duyệt trước + 3 phương án Hook
- **B.** Phân tích **link / lời thoại đối thủ** (bạn dán 1 hoặc nhiều link TikTok/Shorts, caption hoặc transcript vào chat) → lập Ma trận so sánh đối thủ và viết lại phiên bản mới hay hơn, 100% nguyên bản
- **C.** Lập **chuỗi Series nối đuôi (3–5 tập Open Loop)** từ ngách hoặc từ ghi chú / danh sách chủ đề riêng của bạn (tải file `.txt`/`.md`/`.csv` hoặc dán trực tiếp)
- **D.** Đã chốt sẵn 1 chủ đề cụ thể (tên chỉ báo / app / kiến thức) → Fact-check Web Search và xuất Báo cáo 3 Hook ngay

### Q2. Góc mở đầu Hook (2 giây đầu quyết định tỷ lệ xem hết)?
- **A. (Khuyên dùng)** **Viết sẵn cả 3 phương án Hook** (Nỗi đau + Miễn phí / Cảnh báo sai lầm / Bóc sự thật) để bạn chọn câu ưng nhất trước khi chốt JSON
- **B.** Tập trung góc **Nỗi đau + Tiện lợi miễn phí** (*"Nếu chỉ có điện thoại để..., bạn vẫn dùng được... miễn phí..."*)
- **C.** Tập trung góc **Cảnh báo sai lầm / Đảo ngược niềm tin** (*"90% người mới mất tiền vì bỏ qua bước này..."*)
- **D.** Tập trung góc **Bóc sự thật / Giải quyết bế tắc** (*"Tại sao cài chỉ báo X xong vào lệnh vẫn toàn dính SL?"*)

### Q3. Mục tiêu chuyển đổi của kịch bản (Goal & CTA cuối video)?
- **A. (Khuyên dùng)** **Kéo Follow bằng vòng lặp mở (Open Loop Series)** — cuối video nêu nhược điểm mặc định và hẹn giải quyết ở tập sau (*"Theo dõi @handle để xem tập sau"*)
- **B.** **Kéo Comment / Tương tác** — gợi mở người xem bình luận từ khóa để nhận thông số/checklist
- **C.** **Kéo Lưu video (Save) / Chia sẻ** — cấu trúc bước làm hoặc checklist cô đọng khiến người xem bấm Lưu

### Q4. Độ dài & Nhịp độ kịch bản?
- **A. (Khuyên dùng)** **Chuẩn viral 30–38 giây** (~110–155 từ tiếng Việt, 6–8 phân cảnh nhịp nhanh)
- **B.** **Siêu ngắn bắt trend 15–25 giây** (~65–100 từ, 4–5 phân cảnh dồn dập)
- **C.** **Giải thích chuyên sâu 45–60 giây** (~170–220 từ, hướng dẫn kỹ từng bước)

### Q5. Mức độ bàn giao & Kênh áp dụng?
- **A. (Khuyên dùng)** Xuất trọn bộ nối thẳng sang `tiktok-ai-video-studio`: **Báo cáo Fact-Check + `projects/<slug>.json` chuẩn QC 100 điểm** để Claude tự tạo giọng 48 kHz và xuất video MP4 9:16 ngay trong khung chat!
- **B.** Chỉ xuất **bản thảo lời thoại 8 câu (text)** để bạn duyệt câu chữ trước — duyệt xong mới đóng gói sang `projects/<slug>.json`
*(Kèm tên kênh `@handle` của bạn; tự động thêm disclaimer an toàn chính sách TikTok nếu thuộc ngách tài chính/trading).*

---

## Quick-Reply Hint
> *Bạn chỉ cần chọn nhanh (ví dụ: **`1A, 2A, 3A, 4A, 5A, kênh @tenkenh`**) hoặc nhắn **`Mặc định`** để mình chạy ngay!*
