# Hướng Dẫn Dùng `tiktok-ai-video-studio` Trên Claude.ai Chat (Tự Tạo Giọng, Clone & Nghe Thử A/B Ngay Trong Chat)

> **100% khép kín ngay trong khung chat Claude.ai — không cần máy tính, không cần MCP, không cần mở bất kỳ website nào bên ngoài!**

## 1. Thiết Lập 1 Lần Duy Nhất Trong Claude.ai (30 Giây)
1. **Cài 2 Skill:** Vào **Claude.ai → Settings → Capabilities → Skills → Upload skill** → tải 2 file `.zip` (`tiktok-script-research-claude.zip` & `tiktok-ai-video-studio-claude.zip`) và bật **ON**.
2. **Bật kết nối cho Claude (chỉ bật 1 lần):**
   - Vào **Settings → Capabilities → Code execution and file creation**
   - Bật **ON**: **`Allow network egress`** → chọn **`All domains`** *(hoặc thêm `api.vieneu.io`, `github.com`, `huggingface.co`)*
   - Mở cuộc chat mới → xong!

---

## 2. Quy Trình Tạo, Nghe Thử & Lưu "Bộ Giọng Clone" Ngay Trong Claude Chat

Bạn có thể xây dựng **cả một Bộ Giọng Clone** (giọng của chính bạn, giọng đồng nghiệp được cấp phép, giọng review nhanh, giọng kể chuyện chậm...) hoàn toàn miễn phí ngay trong Claude:

### Bước 1 — Thả file mẫu (4–6 giây giọng rõ) & Clone + Nghe thử A/B ngay
- Thả 1 file ghi âm `.m4a`/`.mp3`/`.wav` hoặc video `.mp4` bất kỳ vào khung chat Claude và nhắn:
  > `Dùng skill tiktok-ai-video-studio, clone giọng từ file này đặt tên là "Giọng Kênh Chính" và cho tôi nghe thử so sánh trước khi làm video.`
- Claude tự chạy `clone-preview` và trả về **ngay trong khung chat 3 thứ**:
  1. **Trình Nghe Thử So Sánh A/B (`giong_kenh_chinh_player.html`):** Mở bấm **Play** để nghe đối chiếu trực tiếp **Giọng Gốc (4.8s)** vs **Giọng AI Đã Clone** + xem **điểm giống SECS** (`>= 0.80` là rất giống!).
  2. **File âm thanh nghe thử (`giong_kenh_chinh_preview.mp3`):** Nghe trực tiếp trên điện thoại iOS/Android.
  3. **Hồ sơ giọng nhỏ gọn (`giong_kenh_chinh.json`, chỉ ~17 KB):** Chứa toàn bộ đặc trưng giọng để tái sử dụng mãi mãi!

### Bước 2 — Tinh chỉnh cho đến khi ưng 100% (không cần tải lại file gốc)
- Muốn nghe giọng clone đọc thử 1 câu bất kỳ? Nhắn: *"Cho giọng clone vừa tạo đọc thử câu: ..."*
- Điểm SECS chưa cao hoặc đầu file bị tạp âm? Nhắn: *"Thử cắt đoạn sạch hơn từ giây thứ 8 để clone lại giúp tôi."*

### Bước 3 — Lưu thành "Bộ Giọng Clone" trong Claude Project để dùng lại cho 100 video
- Tạo 1 **Claude Project** tên `TikTok Studio` → tải các file giọng `.json` (~17 KB mỗi giọng, ví dụ `giong_kenh_chinh.json`, `giong_review.json`...) vào mục **Project Knowledge**.
- Từ mọi cuộc chat sau trong Project đó, Claude tự quét thấy toàn bộ Bộ Giọng Clone của bạn (`bank-list`) và liệt kê sẵn để bạn chọn chỉ với 1 câu:
  > `Xuất video MP4 9:16 từ kịch bản này bằng giọng giong_kenh_chinh.json trong Project.`

---

## 3. Hoặc Chọn Nhanh 700+ Giọng AI 48 kHz Miễn Phí (Casting Chi Tiết 6 Phong Cách)
- Khi dùng giọng AI, Claude sẽ chủ động hỏi rõ **Giới tính (Nam/Nữ) · Vùng miền (Bắc/Nam/Trung) · 6 Phong cách (Tin tức rõ ràng / Nhẹ nhàng / Trầm ấm / Vui nhộn TikToker / Kể chuyện / Mạnh mẽ) · Tốc độ đọc · Có nghe thử 4 giây trước không** — không bao giờ tự đoán thay bạn!

---

## 4. Cơ Chế 95% Hiểu Nhu Cầu & Kiểm Duyệt Độc Lập Tự Động (Chống AI Slop)
- **Không tự suy diễn các quyết định của bạn:** Trước khi làm, Claude tính **Độ Rõ Nhu Cầu** — chỉ triển khai khi đạt **`>= 95%`** (mọi mục thiếu đều hỏi dạng gợi ý `A / B / C` để bạn chọn nhanh).
- **Tự chạy kiểm duyệt 2 cổng độc lập (`independent_audit.py`):**
  - **Gate 1 (Trước khi lồng tiếng):** Tự chấm 8 tiêu chí / 100đ, chặn 30 cụm văn mẫu AI Slop, kiểm tra biến thiên nhịp nhấn giọng `delivery`, xuất gói **`review/<slug>_blind_review_prompt.md`** để đánh giá độc lập (bạn cũng có thể thả file này sang 1 cửa sổ chat Claude mới hoàn toàn để 1 AI độc lập khác chấm mù 100%!).
  - **Gate 2 (Sau khi xuất MP4):** Tự kiểm tra codec 9:16, đo âm lượng thực tế, phát hiện khoảng câm chết >1.6s và xuất **ảnh 6 khung hình `review/<slug>_contact_sheet.png`** để soi lỗi hình ảnh/dấu tiếng Việt trước khi bàn giao!
