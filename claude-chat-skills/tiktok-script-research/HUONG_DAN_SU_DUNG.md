# Hướng Dẫn Sử Dụng `tiktok-script-research` Trên Claude.ai Chat (Điện Thoại / Web — Không Cần Máy Tính)

Skill này tối ưu **100% cho Claude.ai Chat trên điện thoại / trình duyệt**: dùng trực tiếp **Web Search tích hợp sẵn của Claude** (không gọi `curl`/`yt-dlp` bị chặn trong sandbox) và chạy toàn bộ bộ chấm điểm **100 điểm + sổ chống trùng lặp** bằng Python thuần không cần mạng!

---

## 3 Luồng Nghiên Cứu Tự Nhận Diện
1. **Luồng 1 (Từ khóa / Chỉ báo / App):** Bạn nhắn *"Nghiên cứu kịch bản cài chỉ báo SuperTrend trên điện thoại"* → Claude tự tìm Web/TradingView có **nguồn dẫn URL thật**.
2. **Luồng 2 (Phân tích đối thủ):** Bạn dán nội dung/transcript/mô tả của 1 hoặc nhiều video đối thủ → Claude lập **Ma trận so sánh đối thủ** & tìm góc làm hay hơn.
3. **Luồng 3 (Tài liệu riêng):** Bạn đính kèm file `.txt`/`.md`/`.csv` danh sách chủ đề riêng → Claude đối chiếu `content_bank.json` tránh trùng lặp & bẻ thành chuỗi series.

---

## Quy Trình 3 Bước Ngay Trên Điện Thoại
1. **Nhắn yêu cầu ngắn** → Claude chủ động hỏi gợi ý chọn nhanh (Nguồn · Góc Hook · Mục tiêu CTA · Độ dài · Duyệt trước hay xuất JSON).
2. **Duyệt Báo cáo Research Markdown:** Claude luôn đưa **Bảng Fact-Check có URL** + **3 Phương án Hook** để bạn chọn (`"Chọn Hook 1, xuất JSON"`).
3. **Nhận trọn bộ đầu vào nối sang skill làm video (`tiktok-ai-video-studio`):**
   - Báo cáo **chấm điểm thang 100** (5 tiêu chí × 20đ).
   - File **`projects/<slug>.json`** chuẩn cấu trúc.
   - **Đoạn kịch bản Copy 1 chạm** để bạn dán sang web tạo giọng AI / giọng clone trên điện thoại (như `vieneu.io`, Minimax, ElevenLabs...) hoặc tự đọc 35 giây bằng app Ghi âm → thả file âm thanh vào chat để Claude xuất MP4!

> **Mẹo lưu sổ chống trùng lặp trên Claude.ai:** Tạo 1 **Claude Project** tên *"Kênh TikTok Của Tôi"*, upload file `content_bank.json` vào **Project Knowledge** để mọi cuộc chat mới đều nhớ các tập bạn đã làm!
