# Hướng Dẫn Sử Dụng Skill `tiktok-script-research` (Tiền Kỳ: Nghiên Cứu & Tạo Kịch Bản)

File hướng dẫn này đi kèm trực tiếp trong gói skill **`tiktok-script-research`**, giúp bạn (và Claude / Antigravity) nghiên cứu chủ đề, bóc tách video đối thủ, viết kịch bản 35s chuẩn giữ chân, kiểm định QC và xuất sẵn đầu vào nối thẳng sang skill dựng video **`tiktok-ai-video-studio`**.

---

## 1. Quy Trình 4 Giai Đoạn

```text
[00. Chủ động hỏi gợi ý chọn nhanh]
        │
        ▼
[0A. Nghiên cứu / Bóc băng đối thủ (analyze_reference.py) / Fact-check]
        │  → research/<slug>_brief.json
        ▼
[0B. Viết kịch bản viral 30–38s (Hook → Quick Win → Pattern Interrupt → Solution → Open Loop)]
        │
        ▼
[0C. Cổng Kiểm định QC tự động (validate_script.py)]
        │  → Check số từ (~4.2 từ/s), highlight vàng, phiên âm Anh-Việt, luật tài chính TikTok
        ▼
[0D. Bàn giao đầu vào]
        ├── projects/<slug>.json                (nối thẳng vào /make-video)
        └── research/<slug>_recording_sheet.md  (phiếu đọc 1 lượt nếu thu giọng thật)
```

---

## 2. Cơ Chế Chủ Động Hỏi Gợi Ý Chọn Nhanh

Khi bạn gõ ngắn gọn (ví dụ: `/research-script chủ đề trade vàng`), skill sẽ tự bỏ qua mục bạn đã nêu và **chủ động hỏi chọn nhanh trong 1 lượt duy nhất**:

1. **Nguồn khởi đầu:** `A. Đề xuất 5 ý tưởng mới theo ngách` · `B. Bóc tách 1 link TikTok/Shorts đối thủ` · `C. Lập chuỗi Series 3–5 tập Open Loop` · `D. Fact-check & viết thẳng 1 chủ đề cụ thể`
2. **Góc đánh Hook (2 giây đầu):** `A. Nỗi đau + Miễn phí điện thoại` · `B. Cảnh báo sai lầm` · `C. Bóc sự thật` · `D. Viết sẵn cả 3 Hook để chọn trước`
3. **Mục tiêu chuyển đổi (CTA):** `A. Kéo Follow (hẹn tập sau)` · `B. Kéo Comment` · `C. Kéo Lưu video (Save)`
4. **Độ dài & Nhịp độ:** `A. Chuẩn viral 30–38s (~110–155 từ)` · `B. Siêu ngắn 15–25s` · `C. Chuyên sâu 45–60s`
5. **Mức độ bàn giao & Kênh (`@handle`):** `A. Xuất trọn bộ JSON + QC + Phiếu thu âm` · `B. Chỉ xuất bản thảo text duyệt lời trước`

> Bạn chỉ cần trả lời gọn kiểu **`1A, 2D, 3A, 4A, 5A, kênh @tenkenh`** hoặc nhắn **`Mặc định`**.

---

## 3. Input Cần Chuẩn Bị (Chỉ Cần 1 Trong 4)

| Trường hợp | Input bạn cần đưa |
| :--- | :--- |
| **Tìm ý tưởng mới** | 1 từ khóa/ngách rộng (vd: *"chỉ báo trade vàng cho người mới"*, *"mẹo AI văn phòng"*) |
| **Học từ video đối thủ** | 1 link TikTok / YouTube Shorts (hoặc đường dẫn file `.mp4` trên máy) |
| **Làm chuỗi Series** | Chủ đề lớn + số tập mong muốn (vd: *"lập series 5 tập về chỉ báo xu hướng"*) |
| **Viết thẳng 1 tập** | Tên chỉ báo/app + `@handle` kênh (thông số/tác giả skill sẽ hỗ trợ kiểm chứng) |

---

## 4. Mẫu Prompt Copy-Paste Dùng Ngay

**Mẫu A — Gọi nhanh để skill tự hỏi gợi ý:**
```text
/research-script chủ đề hướng dẫn chỉ báo giao dịch vàng trên điện thoại
```

**Mẫu B — Bóc tách link video đối thủ & viết lại bản hay hơn:**
```text
/research-script https://vt.tiktok.com/... --handle @tenkenhcuaban
```

**Mẫu C — Lập chuỗi 4 tập nối đuôi (Open Loop Series):**
```text
Dùng skill tiktok-script-research lập kế hoạch chuỗi 4 tập nối đuôi về chỉ báo SuperTrend (Tập 1 cài đặt → Tập 2 chỉnh thông số → Tập 3 lọc nhiễu EMA 200 → Tập 4 quản lý vốn), kênh @tenkenhcuaban, viết trước bản thảo Tập 1 để tôi duyệt.
```

---

## 5. Lệnh Chạy Công Cụ Đi Kèm

```bash
# Bóc băng & phân tích nhịp độ video đối thủ
python3 scripts/analyze_reference.py "<link_tiktok_hoac_file_mp4>"

# Kiểm định QC kịch bản JSON & tự xuất phiếu thu âm giọng thật 1 lượt
python3 scripts/validate_script.py projects/<slug>.json
```

Sau khi đạt **0 lỗi QC**, chuyển thẳng `projects/<slug>.json` sang skill **`tiktok-ai-video-studio`** (lệnh `/make-video`) để sản xuất video MP4 `1080×1920`!
