# Hướng Dẫn Sử Dụng Skill `tiktok-script-research` (Tiền Kỳ 3 Luồng Chuẩn Kiểm Định)

Skill **`tiktok-script-research`** tự động hóa toàn bộ khâu **Nghiên cứu → Xác minh sự thật có nguồn dẫn → Đề xuất 3 Hook → Báo cáo Markdown cho bạn duyệt → Chấm điểm 100 → Xuất `projects/<slug>.json`** nối thẳng vào skill dựng video **`tiktok-ai-video-studio`**.

---

## 1. Tự Động Nhận Diện & Chia 3 Luồng Nghiên Cứu

Bạn chỉ cần đưa đầu vào theo bất kỳ kiểu nào dưới đây — skill sẽ **tự nhận diện đúng luồng**:

| Luồng | Khi bạn đưa đầu vào gì? | Hệ thống tự làm gì? |
| :--- | :--- | :--- |
| **Luồng 1: Web / TradingView (`web_topic`)** | 1 từ khóa, ngách, tên chỉ báo hoặc tên app *(vd: "chỉ báo SuperTrend", "cách đặt lệnh OCO Binance")* | Tra cứu Web / TradingView **kèm nguồn dẫn URL thật**, xác minh chính xác tên tác giả, thông số mặc định và lỗi người mới hay gặp (cấm AI bịa đặt) |
| **Luồng 2: Đối thủ 1 hoặc 5–10 link (`competitor_batch`)** | 1 link hoặc danh sách 5–10 link TikTok/Shorts (hoặc file `links.txt`) | Chạy `scripts/analyze_reference.py` tải & bóc băng toàn bộ, đo tốc độ nói (`từ/giây`), trích Hook 4.5s đầu và lập **Ma trận so sánh đối thủ** (`research/batch_*_matrix.md`) |
| **Luồng 3: Tài liệu riêng của bạn (`my_docs`)** | File `.md`/`.txt`/`.csv` chứa ghi chú chuyên môn hoặc danh sách chủ đề của bạn | Đọc tài liệu gốc, đối chiếu chống trùng lặp, bổ sung xác minh Web nếu cần và bẻ thành kịch bản/chuỗi series giữ nguyên góc nhìn của bạn |

---

## 2. Quy Trình 5 Bước & 4 Cổng Kiểm Soát Chất Lượng

```text
[00. Tự nhận diện Luồng 1 / 2 / 3 + Hỏi gợi ý chọn nhanh nếu thiếu thông tin]
        │
        ▼
[0A. Kiểm tra sổ trùng lặp (content_bank.py) + Nghiên cứu có nguồn dẫn URL]
        │
        ▼
[0B. Xuất Báo cáo Research Markdown (research/<slug>_research_report.md)]
        │  • Bắt buộc có: Nỗi đau + Bảng Fact-Check có URL + 3 PHƯƠNG ÁN HOOK + Tập sau
        │  ★ DỪNG CHỜ BẠN DUYỆT & CHỌN HOOK 1 / 2 / 3 ★
        ▼
[0C. Biên dịch projects/<slug>.json + Chấm điểm thang 100 (validate_script.py)]
        │  • 5 tiêu chí x 20đ (Chuẩn xuất bản >= 80/100 & 0 lỗi chính sách TikTok)
        │  • Tự ghi vào sổ research/content_bank.json chống trùng lặp về sau
        ▼
[0D. Bàn giao sang /make-video]
        ├── projects/<slug>.json                (nối thẳng vào dựng video)
        └── research/<slug>_recording_sheet.md  (phiếu đọc 1 lượt nếu thu giọng thật)
```

---

## 3. Thang Điểm Chấm Kịch Bản Tự Động (100 Điểm)

Mỗi kịch bản trước khi qua khâu render đều được `scripts/validate_script.py` chấm minh bạch:
1. **Hook & 2 giây đầu (20đ):** Có `hookTitleStyle`, dài gọn 10–30 từ, không mở đầu rườm rà (*"Xin chào các bạn..."*), có từ khóa hút view / callout.
2. **Nhịp giữ chân & Pattern Interrupt (20đ):** Tổng thời lượng vàng 24–44s, đủ >= 4 cảnh không bị dông dài, có điểm ngắt nhịp cảnh báo (`warning` / `alert` / `impact`).
3. **Giá trị thực tế & Độ rõ ràng (20đ):** Chia bước rõ ràng (`BƯỚC 1..N` hoặc thẻ `concept_cards`), đa dạng cảnh, từ khóa `highlightWords` khớp 100% lời thoại.
4. **CTA & Vòng lặp mở Open Loop (20đ):** Có `endCard`, hẹn rõ tiêu đề `VIDEO SAU`, có `@handle` kêu gọi Follow.
5. **An toàn chính sách TikTok & Kỹ thuật TTS (20đ):** 0 cụm từ cấm (*"chắc thắng 100%"*, *"bao lãi"*...), có dòng miễn trừ trách nhiệm tài chính, không sót từ tiếng Anh chưa có phiên âm TTS.

---

## 4. Mẫu Lệnh & Prompt Dùng Ngay

**Luồng 1 (Chủ đề mới + Fact-check Web/TradingView):**
```text
/research-script chỉ báo SuperTrend giao dịch vàng trên điện thoại --handle @tenkenhcuaban
```

**Luồng 2 (Quét hàng loạt nhiều link TikTok đối thủ):**
```text
/research-script phân tích 5 link đối thủ này giúp tôi tìm góc Hook hay nhất:
https://vt.tiktok.com/...
https://vt.tiktok.com/...
```
*(Hoặc chạy thẳng CLI: `python3 scripts/analyze_reference.py --file research/links.txt`)*

**Luồng 3 (Từ danh sách chủ đề / tài liệu riêng của bạn):**
```text
/research-script đọc file ghi chú của tôi ở notes/kien_thuc_trade.md, lọc chủ đề chưa làm trong content_bank.json và lập báo cáo research cho tập tiếp theo.
```

**Quản lý sổ chống trùng lặp & tập Open Loop đang chờ:**
```bash
python3 scripts/content_bank.py list           # Xem tất cả tập đã làm
python3 scripts/content_bank.py open-loops     # Xem các tập "VIDEO SAU" đã hứa nhưng chưa làm
python3 scripts/content_bank.py check "RSI"    # Kiểm tra chủ đề có bị trùng tập cũ không
```
