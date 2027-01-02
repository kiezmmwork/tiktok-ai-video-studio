# Tiêu Chí Đánh Giá Của Agent Kiểm Duyệt Độc Lập (`Independent Reviewer Agent Rubric`)

> **NGUYÊN TẮC TÁCH BIỆT VAI TRÒ (Separation of Duties):**
> **Agent tạo nội dung (Author Agent)** KHÔNG ĐƯỢC tự chấm đậu cho chính mình!
> Mọi kịch bản và video thành phẩm PHẢI đi qua **Cơ chế Kiểm duyệt Độc lập 2 tầng**:
> - **Tầng 1 (Tự động chạy bằng code — Khách quan 100%):** `scripts/independent_audit.py` chạy tự động ở cả **Gate 1 (Script Audit)** và **Gate 2 (Final MP4 Audio + Visual Contact Sheet Audit)**.
> - **Tầng 2 (Independent Reviewer Agent — Đọc mù, không thiên vị):** 1 Agent độc lập (Subagent ngữ cảnh sạch trên Claude Code / Antigravity, HOẶC **Blind Adversarial Critic Pass** tách riêng + gói `blind_review_prompt.md` mở ở chat thứ 2 trên Claude.ai) đọc **CHỈ sản phẩm đầu ra + báo cáo máy + ảnh contact sheet** (KHÔNG đọc lời biện minh của Author!) và đưa phán quyết nghiêm khắc.

---

## 1. Cách Kích Hoạt Agent Độc Lập Theo Từng Nền Tảng

- **Trên Claude Code / Antigravity (Có Subagent độc lập thật):**
  - BẮT BUỘC gọi subagent **`tiktok-quality-reviewer`** (Claude Code) hoặc `invoke_subagent` (Antigravity, role `Independent TikTok Quality Reviewer`) ở ngữ cảnh mới hoàn toàn, **CHỈ truyền vào**:
    1. File tiêu chí này (`independent_reviewer_rubric.md`)
    2. Sản phẩm cần chấm: `projects/<slug>.json` + `review/<slug>_script_audit.json` (Gate 1) HOẶC `review/<slug>_video_audit.json` + `review/<slug>_contact_sheet.png` (Gate 2)
    3. Bản tóm tắt các lựa chọn User đã chốt (để kiểm tra xem Author có tự suy diễn làm sai ý User không!).
- **Trên Claude.ai Web / Mobile Chat (1 container / 1 khung chat):**
  1. **Bắt buộc chạy tự động `scripts/independent_audit.py`** (Gate 1 trước khi lồng tiếng; Gate 2 ngay sau khi xuất MP4) — nếu máy trả `VERDICT: REVISE` (exit code 1) thì **CẤM bàn giao**, phải sửa rồi chạy lại!
  2. **Bắt buộc chạy 1 lượt Đánh Giá Phản Biện Mù (Adversarial Blind Critic Pass):** Mở đọc lại `review/<slug>_blind_review_prompt.md` + kiểm tra trực quan 6 khung hình trong `review/<slug>_contact_sheet.png` với tâm thế **phải soi ra ít nhất 2 điểm yếu / rủi ro AI Slop / lỗi tự suy diễn ý user** trước khi được phép kết luận `VERDICT: PASS`.
  3. **Bàn giao kèm file `review/<slug>_blind_review_prompt.md`** (và `contact_sheet.png`) để bất cứ lúc nào User muốn 1 **cửa sổ chat Claude thứ 2 hoàn toàn độc lập (0% trí nhớ chung)** đánh giá lại, chỉ cần thả file đó sang là xong!

---

## 2. Bộ Tiêu Chí Gate 1 — Kiểm Duyệt Kịch Bản & Chống AI Slop (Thang 100đ)

| # | Tiêu chí | Điểm | Điều kiện ĐẠT (Pass) | Lỗi CHẶN NGAY (Blocking Defect) |
| :-: | :--- | :-: | :--- | :--- |
| 1 | **Hook 2 giây đầu** | `15` | Vào thẳng nỗi đau/lợi ích, 10–26 từ, có điểm giữ mắt | Mở đầu *"Xin chào các bạn..."*, *"Trong video hôm nay..."* |
| 2 | **Chống AI Slop & Văn nói tự nhiên** | `20` | 0 cụm văn mẫu/dịch máy, nghe như người Việt nói thật | Có `>= 2` cụm trong danh sách đen 30 cụm AI Slop hoặc câu văn dịch máy cứng nhắc |
| 3 | **Nhịp câu & Điểm nhấn chống đều đều** | `15` | Có `>= 2` câu ngắn đấm nhịp (2–10 từ), `delivery` biến thiên tốc độ (`spread >= 0.08`), có `pauseBeforeMs` & `emphasisWords` | Mọi cảnh đọc 1 tốc độ phẳng lì, câu dài >24 từ không dấu ngắt hơi |
| 4 | **Độ cụ thể & Fact-Check** | `15` | `>= 3` số liệu/thông số/tên nút/tác giả xác thực, 0 placeholder | Còn `[Cần bạn xác nhận]`, `TODO`, hoặc nói chung chung không có thông số thật |
| 5 | **Khớp Hình – Lời (Visual Sync)** | `10` | `highlightWords` nằm nguyên văn trong lời thoại, `visual.kind` hợp lệ, timing callout/zoom khớp độ dài cảnh | Cảnh nói một đằng hình minh họa một nẻo hoặc lỗi schema |
| 6 | **CTA & Vòng lặp mở (Open Loop)** | `10` | End Card rõ tiêu đề tập sau + `@handle` đúng của User | Thiếu lý do bấm Follow hoặc sai `@handle` |
| 7 | **An toàn Chính sách TikTok** | `10` | 0 cụm cam kết lãi/chắc thắng; chủ đề tài chính có `disclaimer` | Có *"chắc thắng"*, *"100% thắng"*, *"bao lãi"* hoặc thiếu disclaimer tài chính |
| 8 | **Tôn trọng Quyết định User (95% Intent)** | `5` | 100% khớp các lựa chọn User đã chốt (Hook, góc nội dung, giọng, `@handle`) | Author tự ý chọn thay User hoặc bỏ qua yêu cầu User đã chọn! |

---

## 3. Bộ Tiêu Chí Gate 2 — Kiểm Duyệt Video MP4 & Âm Thanh Sau Render (Thang 100đ)

| # | Tiêu chí | Điểm | Điều kiện ĐẠT (Pass) | Lỗi CHẶN NGAY (Blocking Defect) |
| :-: | :--- | :-: | :--- | :--- |
| 1 | **Chuẩn Video 9:16 & Codec** | `20` | H.264 + AAC hợp lệ, đúng tỷ lệ dọc 9:16 (`720x1280` hoặc `1080x1920`) | Sai tỷ lệ, thiếu track audio, file hỏng |
| 2 | **Âm lượng & Không Vỡ Tiếng** | `20` | `mean_volume` trong khoảng `-26 dB` đến `-10 dB`, `max_volume <= -0.1 dB` | Mất tiếng, quá nhỏ (`< -28 dB`) hoặc rè vỡ nặng |
| 3 | **Chống Khoảng Chết (Anti-Dead-Air)** | `15` | Không có khoảng im lặng chết `> 1.6s` giữa video | Có khoảng câm kéo dài làm tụt giữ chân |
| 4 | **Khớp Phụ Đề & Thời Lượng Cảnh** | `15` | 100% cảnh có phụ đề, thời lượng MP4 khớp kịch bản (`sai số <= 1.5s`) | Cảnh mất phụ đề hoặc bị cắt cụt lời cuối |
| 5 | **Kiểm Tra Trực Quan 6 Khung Hình (`contact_sheet.png`)** | `20` | Đủ 6 mốc Hook → Steps → Warning → End Card rõ nét, không đen màn, tiếng Việt đủ dấu không đè chữ | Màn hình đen, mất dấu tiếng Việt, chữ tràn viền hoặc đè lên nhau |
| 6 | **Sẵn Sàng Đăng Mobile / Claude.ai** | `10` | Dung lượng `< 28 MB`, có `+faststart`, đúng disclaimer | Quá 30 MB không tải được trên Claude.ai |

---

## 4. Định Dạng Phán Quyết Bắt Buộc Của Independent Reviewer Agent

Mỗi lượt review độc lập PHẢI kết thúc bằng đúng 1 trong 3 phán quyết sau:
- **`VERDICT: PASS`** — Điểm `>= 85/100`, `0` lỗi chặn, đã xác minh không tự suy diễn ý User → được phép bước sang giai đoạn tiếp theo / bàn giao!
- **`VERDICT: REVISE`** — Có lỗi chặn hoặc điểm `< 85/100` → liệt kê rõ từng lỗi theo ID cảnh (`[04_step2_warn_dup] ...`) để Author Agent sửa ngay rồi chạy kiểm duyệt lại *(tối đa 2 vòng tự sửa)*.
- **`VERDICT: BLOCK_NEED_USER_DECISION`** — Phát hiện thông số chưa xác minh hoặc quyết định thuộc quyền người dùng mà Author tự đoán → **DỪNG NGAY** và đặt câu hỏi dạng gợi ý `A / B / C` cho User quyết!
