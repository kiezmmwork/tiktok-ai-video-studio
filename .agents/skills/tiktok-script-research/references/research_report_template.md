# Mẫu Báo Cáo Research Duyệt Trước (`research/<slug>_research_report.md`)

> **Quy tắc bắt buộc:** Sau khi nghiên cứu xong, LUÔN xuất file `research/<slug>_research_report.md` theo đúng cấu trúc dưới đây và **DỪNG CHỜ USER DUYỆT** (chọn 1 trong 3 phương án Hook hoặc góp ý sửa) rồi mới biên dịch sang `projects/<slug>.json`.

```markdown
# Báo Cáo Research & Kịch Bản — <Tên Chủ Đề>

- **Luồng tự nhận diện:** `Luồng 1 (Web/TradingView)` | `Luồng 2 (Bóc tách đối thủ)` | `Luồng 3 (Tài liệu riêng)`
- **Kiểm tra sổ trùng lặp (`content_bank.json`):** ✅ Chủ đề MỚI hoàn toàn *(hoặc 🔗 Nối tiếp Open Loop từ tập `<slug_cu>`)*
- **Đối tượng mục tiêu:** <vd: Người mới giao dịch vàng chỉ dùng điện thoại>
- **Kênh CTA:** `<@handle>` · **Thời lượng mục tiêu:** ~35 giây (~130–155 từ)

---

## 1. Phân Tích Nỗi Đau & Cơ Hội Nội Dung
- **Nỗi đau chính của người xem:** ...
- **Khoảng trống đối thủ chưa làm tốt (nếu chạy Luồng 2):** ...
*(Nếu chạy Luồng 2 hàng loạt, chèn tóm tắt bảng Ma trận đối thủ từ `research/batch_*_matrix.md`)*

---

## 2. Bảng Xác Minh Sự Thật (Fact-Check Có Nguồn Dẫn)

> Cấm AI bịa tên tác giả, tên chỉ báo hoặc thông số. Mục nào chưa tìm được nguồn uy tín phải ghi rõ `[Cần bạn xác nhận]`.

| Hạng mục | Thông tin đã xác minh | Nguồn dẫn (URL / Tài liệu gốc) |
| :--- | :--- | :--- |
| Tên nền tảng / App | ... | `https://...` |
| Tên chỉ báo / Tính năng chuẩn | ... | `https://...` |
| Tên tác giả chuẩn (chính xác từng ký tự) | ... | `https://...` |
| Thông số mặc định (`Inputs`) | ... | `https://...` |
| Lỗi / Nhược điểm thực tế cần cảnh báo | ... | `https://...` |

---

## 3. Đề Xuất 3 Phương Án Hook (2 Giây Đầu — Bắt Buộc Chọn 1)

| Phương án | Câu Hook nguyên văn (0–4s) | Góc tâm lý | Lý do giữ chân |
| :--- | :--- | :--- | :--- |
| **Hook 1 (Khuyên dùng)** | *"..."* | Nỗi đau + Miễn phí | ... |
| **Hook 2** | *"..."* | Cảnh báo sai lầm | ... |
| **Hook 3** | *"..."* | Tò mò / Bóc sự thật | ... |

---

## 4. Khung Kịch Bản Dự Kiến & Móc Nối Tập Sau (Open Loop)

1. **Hook (0–4s):** `[Theo phương án Hook bạn chọn ở Mục 3]`
2. **Bước 1:** ...
3. **Bước 2 + Pattern Interrupt:** ...
4. **Bước 3–5 (Giải pháp cốt lõi):** ...
5. **Twist + CTA Tập Sau:** ...
   - **Thẻ `VIDEO SAU`:** `<TIÊU ĐỀ TẬP SAU>`
   - **Miễn trừ trách nhiệm:** `Nội dung hướng dẫn, không phải lời khuyên đầu tư`

---

## 5. Dự Kiến Điểm Chất Lượng (Thang 100)

| Tiêu chí | Dự kiến | Ghi chú |
| :--- | :---: | :--- |
| 1. Hook & 2 giây đầu | `__/20` | ... |
| 2. Nhịp giữ chân & Pattern Interrupt | `__/20` | ... |
| 3. Giá trị thực tế & Độ rõ ràng | `__/20` | ... |
| 4. CTA & Vòng lặp mở (Open Loop) | `__/20` | ... |
| 5. An toàn chính sách TikTok & TTS | `__/20` | ... |
| **TỔNG ĐIỂM** | **`__/100`** | *(Chuẩn xuất bản: >= 80/100)* |

---

### Bước tiếp theo — Bạn chọn nhanh để mình xuất `projects/<slug>.json`:
- Nhắn **`Chọn Hook 1, duyệt xuất JSON`** (hoặc `Hook 2` / `Hook 3` + góp ý sửa nếu có).
```
