# Công Thức Kịch Bản Viral & Chuẩn Kiểm Định (30–40s TikTok/Reels/Shorts)

## 1. Cấu Trúc 5 Nhịp Giữ Chân (Target: 85–120 từ tiếng Việt)

| Nhịp | Thời lượng | Mục tiêu | Công thức mở lời mẫu |
| :--- | :--- | :--- | :--- |
| **1. Hook** | `0–4s` (15–22 từ) | Chặn ngón tay lướt trong 2 giây đầu | *"Nếu chỉ có điện thoại để [mục tiêu], bạn vẫn dùng được [công cụ] miễn phí ngay trên [nền tảng] nhé."* / *"Đừng [sai lầm phổ biến] nữa, làm đúng 3 bước này để..."* |
| **2. Quick Win** | `5–14s` (20–30 từ) | Đưa ngay hành động thực tế (cấm chào hỏi dài dòng) | *"Bước đầu tiên, mở [App], vào [Mục A] rồi chọn [Nút B]."* |
| **3. Pattern Interrupt** | `15–18s` (10–15 từ) | Đánh thức sự tập trung ở giữa video | *"Khoan hãy bấm vội, vì có rất nhiều bản trùng tên!"* / *"90% người mới bị kẹt ở đúng bước này!"* |
| **4. Core Solution** | `19–28s` (25–32 từ) | Giải quyết dứt điểm + mẹo lưu lâu dài | *"Nhìn kỹ đúng tác giả [X] rồi chọn → Chạm tên để chỉnh thông số → Nhớ lưu bố cục lại."* |
| **5. Twist + Open Loop** | `29–35s` (20–28 từ) | Tạo lý do bắt buộc phải bấm Follow | *"Nhưng đừng [hành động] vội, để mặc định nó chạy rất loạn. Ở video sau mình hướng dẫn cách chỉnh chuẩn nhé."* |

## 2. Công Thức Lập Chuỗi Series Nối Đuôi (Open-Loop Chain)

Mỗi chủ đề chính nên bẻ thành **chuỗi 3–5 tập** để nhân 3–5x lượt Follow tự nhiên:
- **Tập 1 (Cài đặt miễn phí):** *"Cách cài chỉ báo X trên điện thoại"* → Open Loop: *"Để mặc định báo rất loạn, tập sau chỉ cách chỉnh thông số."*
- **Tập 2 (Chỉnh thông số chuẩn):** *"Sửa lỗi chỉ báo X báo loạn trong 30 giây"* → Open Loop: *"Chỉnh xong vẫn dễ dính bẫy khi sideway, tập sau chỉ cách lọc nhiễu."*
- **Tập 3 (Combo lọc nhiễu):** *"Kết hợp chỉ báo X + EMA 200 lọc 80% tín hiệu giả"* → Open Loop: *"Cách đặt Stop Loss / Take Profit đi kèm ở tập sau."*
- **Tập 4 (Quản lý vốn / Sai lầm):** *"3 sai lầm khiến tài khoản bốc hơi dù dùng đúng chỉ báo X"* (`concept_cards`).

## 3. Quy Tắc An Toàn Chính Sách Tài Chính TikTok

- **TUYỆT ĐỐI TRÁNH** các cụm từ cam kết lợi nhuận: *"chắc thắng 100%"*, *"không bao giờ thua"*, *"bao lãi"*, *"x2/x10 tài khoản"*, *"làm giàu nhanh"*.
- **LUÔN CHÈN** `disclaimer` ở phân cảnh cảnh báo / nhắc tới giao dịch:
  `"Nội dung hướng dẫn, không phải lời khuyên đầu tư"` (hoặc `"Nội dung chia sẻ kiến thức, không phải lời khuyên đầu tư"`).

## 4. Cấu Trúc Brief Nghiên Cứu (`research/<slug>_brief.json`)

```json
{
  "slug": "supertrend-xauusd-ep1",
  "niche": "TradingView Mobile Tutorial",
  "targetAudience": "Người mới giao dịch vàng chỉ dùng điện thoại",
  "verifiedFacts": {
    "platform": "TradingView",
    "symbol": "XAUUSD",
    "timeframe": "5m",
    "searchQuery": "Supertrend",
    "exactIndicatorName": "Supertrend",
    "exactAuthor": "KivancOzbilgic",
    "defaultSettings": [
      { "label": "ATR Period", "value": "10" },
      { "label": "ATR Multiplier", "value": "3" }
    ],
    "commonPitfall": "Nhiều bản trùng tên & để mặc định dễ dính tín hiệu giả khi giá đi ngang"
  },
  "hookOptions": [
    "Nếu chỉ có điện thoại để giao dịch vàng, bạn cài ngay chỉ báo xu hướng này miễn phí trên TradingView nhé.",
    "Đừng đoán đỉnh đáy vàng bằng mắt thường nữa, cài ngay chỉ báo miễn phí này trên điện thoại."
  ],
  "selectedHookIndex": 0,
  "openLoopNextEpisode": {
    "title": "LỌC NHIỄU SUPERTREND BẰNG EMA 200",
    "reason": "Mặc định vẫn báo nhiễu khi thị trường đi ngang (sideway)"
  }
}
```

---

## 5. Bộ Quy Tắc Chống "AI Slop" & Thiết Kế Điểm Nhấn Giọng Đọc (BẮT BUỘC)

Mọi kịch bản xuất ra đều bị `scripts/validate_script.py` kiểm duyệt tự động. Vi phạm sẽ bị **chặn hoặc trừ điểm nặng**:

### A. Cấm Tuyệt Đối 20 Cụm Văn Mẫu AI (AI-Slop Blacklist)
**KHÔNG BAO GIỜ viết:** *"Trong thế giới ngày nay"*, *"Trong video hôm nay mình sẽ chia sẻ"*, *"Hãy cùng khám phá"*, *"Hãy cùng tìm hiểu"*, *"Không thể phủ nhận"*, *"Đóng vai trò quan trọng"*, *"Tối ưu hóa hiệu quả"*, *"Thay đổi cuộc đời bạn"*, *"Cực kỳ hiệu quả và mạnh mẽ"*, *"Đừng bỏ lỡ cơ hội"*, *"Chúc các bạn thành công"*, *"Hẹn gặp lại các bạn ở những video tiếp theo"*, *"Cảm ơn các bạn đã xem hết video"*, *"Bạn có biết rằng"*, *"Nhìn chung thì"*, *"Tóm lại là"*, *"Một công cụ vô cùng mạnh mẽ"*, *"Bí mật ít ai biết"*, *"Vô cùng đơn giản và hiệu quả"*.
→ **Cách viết như người thật:** Nói thẳng vào nỗi đau/thao tác ngay từ chữ đầu tiên, dùng khẩu ngữ tự nhiên (*"Khoan đã..."*, *"Nhìn kỹ chỗ này..."*, *"Để mặc định nó chạy loạn lắm..."*).

### B. Quy Tắc Biến Thiên Độ Dài Câu (Sentence Burstiness — Chống Văn Viết Đều Đều)
- **KHÔNG** viết mọi câu dài bằng nhau (15–18 từ liên tục) và **KHÔNG** viết mệnh đề dài quá 24 từ không có dấu ngắt `,` / `.` / `—`.
- **PHẢI** xen kẽ **ít nhất 2–3 câu ngắn đấm nhịp (2–10 từ)** giữa các câu giải thích (10–18 từ). Ví dụ:
  - ❌ *AI Slop:* *"Bước tiếp theo bạn hãy chú ý quan sát thật kỹ danh sách kết quả tìm kiếm để tránh chọn nhầm những chỉ báo có tên giống nhau."*
  - ✅ *Tự nhiên có điểm nhấn:* *"Khoan bấm vội! Nhiều bản trùng tên lắm — chọn nhầm là sai hết tín hiệu."*

### C. Quy Tắc Chi Tiết Cụ Thể (Anti-Vague Fluff)
- Mỗi kịch bản phải có **ít nhất 3 chi tiết xác thực cụ thể** (con số thật, thông số thật như `Key Value = 1`, `ATR = 10`, khung `5m`, tên nút thật như `Indicators`, `Unnamed Save`, tên tác giả thật như `QuantNomad`). Cấm nói triết lý chung chung không áp dụng được ngay!

### D. Quy Tắc Thiết Kế Điểm Nhấn Giọng Đọc (`scene.delivery` — Chống Giọng Đều Đều)
- **PHẢI** cấu hình `delivery` thay đổi nhịp ít nhất ở **3 mốc cảm xúc** trong JSON:
  1. **Cảnh Hook (0–4s):** `tone: "hook"`, `speed: 1.09` + `emphasisWords` (vào nhịp nhanh, bắt tai).
  2. **Cảnh Cảnh báo / Pattern Interrupt:** `tone: "warning"`, `speed: 0.95`, `pauseBeforeMs: 200` (chậm hẳn lại + ngừng 0.2s trước câu cảnh báo để đánh thức người xem!).
  3. **Cảnh Giải pháp & CTA:** `tone: "clear"` (`speed: 1.05`) rồi chuyển `tone: "cta"` (`speed: 1.01`, `pauseBeforeMs: 160`, `pauseAfterMs: 500`).

