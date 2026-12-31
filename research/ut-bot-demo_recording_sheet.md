# Phiếu Thu Âm Giọng Thật — Hướng dẫn cài chỉ báo UT Bot trên điện thoại

- **Kênh CTA:** `@kenhtrading.ai`
- **Hướng dẫn:** Mở app Ghi âm trên điện thoại, đọc **1 lèo liên tục** các câu bên dưới (nghỉ nhẹ ~0.3 giây giữa mỗi câu). Có thể đổi nhẹ từ xưng hô cho tự nhiên, hệ thống `faster-whisper` vẫn tự tách chuẩn từng cảnh.

---

### Câu 1 — HOOK: CÀI CHỈ BÁO TRÊN ĐIỆN THOẠI (23 từ)
> Nếu như chỉ có điện thoại để giao dịch vàng, bạn vẫn cài được chỉ báo này miễn phí ngay trên TradingView nhé.

### Câu 2 — BƯỚC 1: MỞ MỤC CHỈ BÁO (27 từ)
> Bước đầu tiên, bạn mở TradingView rồi đăng nhập tài khoản vào. Tiếp theo vào biểu đồ vàng, rồi ấn chọn mục Chỉ báo ở góc trên.

### Câu 3 — BƯỚC 2: GÕ TÊN: UT BOT (11 từ)
> Gõ tên chỉ báo là UT Bot vào ô tìm kiếm.

### Câu 4 — BƯỚC 2: GÕ TÊN: UT BOT (12 từ)
> Khoan hãy bấm vội, vì sẽ có rất nhiều bản trùng tên.

### Câu 5 — BƯỚC 3: CHỌN ĐÚNG TÁC GIẢ (14 từ)
> Nhìn kỹ đúng tên tác giả QuantNomad trên màn hình rồi mới chọn nhé.

### Câu 6 — BƯỚC 4: CHẠM TÊN ĐỂ CHỈNH (21 từ)
> Quay lại biểu đồ là thấy ngay nhãn mua, bán. Muốn chỉnh thông số thì chạm thẳng vào tên chỉ báo.

### Câu 7 — BƯỚC 5: LƯU BỐ CỤC LẠI (15 từ)
> Nhớ lưu bố cục này lại để lần sau khỏi phải cài lại từ đầu.

### Câu 8 — CẢNH BÁO: ĐỪNG VÀO LỆNH VỘI (30 từ)
> Nhưng nhớ là đừng vào lệnh theo nó vội, để mặc định thì nó chạy rất loạn. Ở video sau mình sẽ hướng dẫn cách chỉnh thông số chuẩn nhé.

---
**Tổng cộng:** 153 từ (~36.4 giây đọc tự nhiên nhịp TikTok).

**Lệnh ghép giọng thật sau khi thu âm:**
```bash
bash scripts/produce.sh projects/ut-bot-demo.json out/ut-bot-demo_myvoice.mp4 /duong/dan/file_ghi_am.m4a
```