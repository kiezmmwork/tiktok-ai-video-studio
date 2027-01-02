# Giao Thức Cổng 95% Hiểu Nhu Cầu & Cấm Tự Suy Diễn (`Intent-95 Protocol`)

> **NGUYÊN TẮC TỐI THƯỢNG:**
> Mọi quyết định thuộc về **người dùng (Human Decisions)** thì AI **TUYỆT ĐỐI KHÔNG ĐƯỢC TỰ SUY LUẬN, TỰ ĐOÁN HAY TỰ ĐIỀN HỘ** (trừ khi người dùng chủ động nhắn rõ *"Mặc định"* hoặc *"Bạn tự quyết giúp mình"*).
> Chỉ được bắt tay vào viết kịch bản JSON hoặc render MP4 khi **Độ Rõ Nhu Cầu (Intent Clarity Score) >= 95%**!

---

## 1. Phân Định Rõ Quyền Quyết Định

### A. Các Phần BẮT BUỘC Người Dùng Quyết (CẤM AI Tự Suy Luận!)
1. **Chủ đề, góc tiếp cận & mục tiêu chuyển đổi** (Kéo Follow Open-Loop / Comment / Save).
2. **Chọn 1 trong 3 phương án Hook** sau khi đọc Báo cáo Research + xác nhận thông tin `[Cần bạn xác nhận]` (nếu có).
3. **Format hình ảnh** (TradingView vector / Ảnh chụp màn hình thật `screenshot_spotlight` / Thẻ kiến thức `concept_cards` / Kết hợp).
4. **Nguồn giọng đọc** (Giọng AI 48 kHz / Giọng trong Bộ Giọng Clone `.json` / Clone giọng mới / File thu âm thật).
5. **Gu giọng AI (khi dùng giọng AI):** Giới tính (`Nam`/`Nữ`) + Vùng miền (`Bắc`/`Nam`/`Trung`) + Phong cách (`Tin tức` / `Nhẹ nhàng` / `Trầm ấm` / `Vui nhộn` / `Kể chuyện` / `Mạnh mẽ`) + Tốc độ nền (`Nhanh`/`Chuẩn`/`Chậm`).
6. **Duyệt nghe thử giọng** (khi clone giọng mới hoặc user yêu cầu nghe thử giọng AI trước khi render full video).
7. **Tên kênh CTA (`@handle`), tài sản/mã minh họa (`XAUUSD`/`BTCUSDT`/khác) & định hướng tập sau (Open Loop).**

### B. Các Phần AI Được Tự Tối Ưu Kỹ Thuật (Không Làm Phiền User)
- Chia phân cảnh chi tiết, tính timing `durationMs`, gán 7 hiệu ứng SFX + nhạc nền không bản quyền.
- Gán `delivery` biến thiên tốc độ (`0.94x–1.10x`), `pauseBeforeMs`, EQ phòng thu để giọng không bị đều đều.
- Chạy tự động kiểm định chống AI Slop (`validate_script.py` + `independent_audit.py`) và tự sửa lỗi kỹ thuật.

---

## 2. Thang Đo Độ Rõ Nhu Cầu 95% (Bắt Buộc Tính Trước Khi Làm!)

### Cho Giai Đoạn Tiền Kỳ (`tiktok-script-research`)
| Hạng mục cần người dùng xác nhận | Trọng số | Trạng thái |
| :--- | :---: | :--- |
| 1. Chủ đề / Ngách / Sản phẩm cụ thể | `20%` | Đã rõ / Cần hỏi |
| 2. Nguồn khởi đầu (Web mới / Link đối thủ / Tài liệu riêng / Series) | `15%` | Đã rõ / Cần hỏi |
| 3. Đối tượng người xem & Văn phong | `15%` | Đã rõ / Cần hỏi |
| 4. Mục tiêu chuyển đổi (CTA Follow / Comment / Save) & Độ dài | `15%` | Đã rõ / Cần hỏi |
| 5. Kênh CTA (`@handle`) & Ranh giới chính sách | `15%` | Đã rõ / Cần hỏi |
| 6. **Chốt sau Research:** Chọn 1/3 Hook + Duyệt Fact-Check + Open Loop | `20%` | Bắt buộc dừng chờ |
| **TỔNG ĐỘ RÕ NHU CẦU** | **`100%`** | **Yêu cầu `>= 95%` mới biên dịch JSON!** |

### Cho Giai Đoạn Sản Xuất (`tiktok-ai-video-studio`)
| Hạng mục cần người dùng xác nhận | Trọng số | Trạng thái |
| :--- | :---: | :--- |
| 1. Kịch bản / JSON nguồn & Format hình ảnh | `20%` | Đã rõ / Cần hỏi |
| 2. Nguồn giọng đọc (AI 48 kHz / Clone bank `.json` / Clone mới / Thu âm thật) | `20%` | Đã rõ / Cần hỏi |
| 3. Gu giọng chi tiết (Giới tính + Vùng miền + Phong cách + Tốc độ — hoặc tên file `.json`/thu âm) | `25%` | Đã rõ / Cần hỏi |
| 4. Kênh `@handle`, Tài sản minh họa & Độ phân giải (`720p` nhanh / `1080p HD`) | `15%` | Đã rõ / Cần hỏi |
| 5. **Duyệt giọng nghe thử** (nếu clone mới hoặc user muốn nghe thử 4s trước) | `20%` | Bắt buộc dừng chờ (hoặc `20%` tự đạt nếu user chọn xuất thẳng) |
| **TỔNG ĐỘ RÕ NHU CẦU** | **`100%`** | **Yêu cầu `>= 95%` mới render MP4!** |

---

## 3. Cách Hỏi Đúng Chuẩn (Dạng Gợi Ý Chọn Nhanh — KHÔNG Hỏi Mơ Hồ!)

Khi **Độ Rõ Nhu Cầu < 95%**, AI PHẢI:
1. **Báo rõ mức độ đã hiểu hiện tại:** Ví dụ: *"Mình đã nắm được **60%** yêu cầu của bạn (chủ đề SuperTrend, kênh @abc). Còn **3 điểm cần bạn chốt** để đạt >= 95% trước khi triển khai:"*
2. **Chỉ hỏi đúng các mục còn thiếu** trong **1 lượt gọn duy nhất**, mỗi mục có sẵn lựa chọn **`A / B / C`** kèm nhãn **`(Khuyên dùng)`** (tuyệt đối không hỏi lại thứ user đã trả lời!).
3. **Chốt bằng 1 dòng tóm tắt & DỪNG CHỜ USER TRẢ LỜI:**
   > *Bạn chỉ cần chọn nhanh (ví dụ: **`1A, 2B, 3A`**) hoặc nhắn rõ ý riêng. Mình sẽ **không tự đoán thay bạn** — chốt xong đủ 95% mình chạy ngay!*
4. **Ngoại lệ duy nhất:** Nếu người dùng chủ động nói *"Dùng mặc định hết đi"* / *"Bạn tự quyết giúp mình"*, khi đó mới được khóa 100% theo các lựa chọn `(Khuyên dùng)` và ghi rõ các lựa chọn đã chốt trong bản tóm tắt trước khi chạy.
