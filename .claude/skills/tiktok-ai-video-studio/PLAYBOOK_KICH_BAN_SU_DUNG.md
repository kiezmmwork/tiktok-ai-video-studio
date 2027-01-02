# Playbook Sử Dụng Bộ 2 Skill TikTok AI Video Studio (Claude.ai Chat — Web & Điện Thoại)

> Tài liệu vận hành ngắn gọn cho **Claude.ai Chat (không cần máy tính, không cần MCP, không mở website ngoài)**.

---

## 1. Thiết Lập 1 Lần Duy Nhất (30 Giây)

1. **Cài 2 Skill `.zip`:** Vào **Claude.ai → Settings → Capabilities → Skills → Upload skill** → tải lần lượt 2 file và bật **ON**:
   - `tiktok-script-research-claude.zip` *(Skill 1 — Tiền kỳ & Kịch bản)*
   - `tiktok-ai-video-studio-claude.zip` *(Skill 2 — Giọng nói, Clone & Dựng MP4 9:16)*
2. **Bật 1 công tắc để Claude tự gọi/clone giọng:**
   - **Settings → Capabilities → Code execution and file creation → Allow network egress = ON → `All domains`** *(hoặc thêm `api.vieneu.io`, `github.com`, `huggingface.co`)*.
3. **Tạo 1 Claude Project tên `TikTok Studio`:**
   - Mọi cuộc chat làm video đều mở trong Project này.
   - Lưu vào **Project Knowledge** 2 loại file siêu nhẹ: `content_bank.json` (nhớ lịch sử tránh trùng tập) và các file **Bộ Giọng Clone `*.json`** (~17 KB/giọng).

---

## 2. Quy Trình Hoạt Động Chuẩn (5 Khâu · 3 Điểm Dừng Hỏi User · 2 Cổng Duyệt Độc Lập)

```text
[0. Cổng 95% Intent] ──► [1. Skill Research] ──► [2. Gate 1: Audit Độc Lập] ──► [3. Skill Studio] ──► [4. Gate 2: Audit MP4]
     (USER CHỐT)          (USER CHỌN 1/3 HOOK)     (Tự chạy · Chặn AI Slop)      (USER CHỐT GIỌNG)     (Âm lượng + Ảnh 6 khung)
```

- **Nguyên tắc 95% Hiểu Nhu Cầu:** AI **không tự suy diễn** quyết định của bạn (Chủ đề · Format · Hook · Gu giọng AI · Duyệt giọng clone · `@handle`). Nếu độ rõ `< 95%`, AI luôn hỏi chọn nhanh `A / B / C (Khuyên dùng)` rồi dừng chờ bạn chốt.
- **Nguyên tắc Tách Biệt Kiểm Duyệt:**
  - **Gate 1 (Trước khi lồng tiếng):** `independent_audit.py audit-script` tự chấm 8 tiêu chí/100đ, chặn 30 cụm AI Slop, kiểm tra biến thiên nhịp nhấn `delivery` (`speed`, `pauseBeforeMs`, `emphasisWords`).
  - **Gate 2 (Sau khi xuất MP4):** `independent_audit.py audit-video` tự kiểm tra codec 9:16, đo âm lượng `volumedetect`, quét khoảng câm `> 1.6s`, xuất ảnh 6 khung `contact_sheet.png` và gói `blind_review_prompt.md` để Agent/Chat độc lập soi mù.

---

## 3. 7 Kịch Bản Sử Dụng Ngắn Gọn

### KB1 · Làm trọn gói từ 1 ý tưởng → MP4 9:16 (Giọng AI 48 kHz)
- **Cần chuẩn bị:** Tên chủ đề/chỉ báo + `@handle` kênh.
- **Prompt mẫu:**
  > `Dùng skill tiktok-script-research, nghiên cứu chủ đề cài chỉ báo SuperTrend trên TradingView điện thoại cho người mới trade vàng, kênh @tenkenhcuaban.`
- **Các điểm Claude dừng hỏi:** (1) Chốt mục tiêu/độ dài đạt ≥95% → (2) Chọn 1 trong 3 Hook → (3) Chọn gu giọng AI (**Nam/Nữ · Bắc/Nam/Trung · 6 phong cách · Tốc độ · Nghe thử 4s?**).
- **Nhận về:** `projects/<slug>.json`, video `.mp4` 9:16, `contact_sheet.png`, `blind_review_prompt.md`, `content_bank.json`.

### KB2 · Xây "Bộ Giọng Clone" (Tạo, Nghe Thử A/B & Tái Sử Dụng Mãi Mãi)
- **Cần chuẩn bị:** 1 file ghi âm `.m4a`/`.mp3`/`.wav` hoặc video `.mp4` có ít nhất **4–6 giây giọng rõ** (giọng bạn hoặc giọng được cấp phép).
- **Prompt mẫu:**
  > *(Đính kèm file giọng)* `Dùng skill tiktok-ai-video-studio, clone giọng từ file này đặt tên "Giọng Kênh Chính" và cho tôi nghe thử so sánh A/B trước khi lưu.`
- **Các điểm Claude dừng hỏi:** Nghe so sánh **Giọng Gốc vs Giọng Clone** + xem điểm **SECS** (`>= 0.80` rất giống) → Chốt lưu hoặc yêu cầu cắt đoạn sạch hơn (`--start 10`).
- **Nhận về:** Trình nghe A/B `_player.html`, `_preview.mp3`, hồ sơ **`~17 KB` `.json`** (thả vào Project Knowledge để mọi video sau tự quét thấy qua `bank-list`).

### KB3 · Bóc tách 1 hoặc nhiều video đối thủ → Viết lại bản hay hơn
- **Cần chuẩn bị:** Link / caption / lời thoại của 1–5 video đối thủ.
- **Prompt mẫu:**
  > `Dùng skill tiktok-script-research, phân tích 2 lời thoại đối thủ này, tìm điểm họ thiếu rồi viết lại kịch bản mới 100% nguyên bản cho kênh @tenkenhcuaban: [dán nội dung].`
- **Các điểm Claude dừng hỏi:** Duyệt Ma trận đối thủ + chọn 1 trong 3 Hook mới.
- **Nhận về:** Ma trận so sánh đối thủ + Báo cáo Fact-Check + `projects/<slug>.json` sạch AI Slop.

### KB4 · Lập chuỗi Series 3–5 tập Open Loop từ ghi chú riêng
- **Cần chuẩn bị:** File `.txt`/`.md`/`.csv` danh sách ý tưởng (cùng `content_bank.json` trong Project).
- **Prompt mẫu:**
  > *(Đính kèm `danh_sach_chu_de.txt`)* `Dùng skill tiktok-script-research, kiểm tra trùng lặp với content_bank rồi chia thành chuỗi 4 tập nối đuôi Open Loop cho kênh @tenkenhcuaban.`
- **Các điểm Claude dừng hỏi:** Chọn tập bắt đầu & chốt 1/3 Hook cho từng tập.
- **Nhận về:** Lộ trình Series nối đuôi + `content_bank.json` cập nhật Open Loop.

### KB5 · Video ngoài TradingView (Ảnh chụp app thật `screenshot_spotlight` / Thẻ kiến thức `concept_cards`)
- **Cần chuẩn bị:** 2–4 ảnh chụp màn hình app thật (nếu dùng `screenshot_spotlight`) hoặc chỉ cần ý tưởng (nếu dùng `concept_cards`).
- **Prompt mẫu:**
  > *(Đính kèm 3 ảnh chụp màn hình)* `Dùng skill tiktok-ai-video-studio, làm video 35s hướng dẫn bật bảo mật 2 lớp trên app này dạng screenshot_spotlight, giọng nam miền Nam trầm ấm, kênh @tenkenhcuaban.`
- **Nhận về:** Video 9:16 zoom khoanh sáng mượt vào từng nút trên ảnh thật (hoặc thẻ đồ họa động) + phụ đề vàng + 7 SFX + nhạc nền.

### KB6 · Ghép giọng thu âm thật 1 lượt (~35s) — Tự lọc ồn & cắt khớp
- **Cần chuẩn bị:** 1 file `.m4a`/`.wav` bạn đọc liền 1 lượt theo phiếu 8 câu.
- **Prompt mẫu:**
  > *(Đính kèm `ghiam_tap1.m4a`)* `Dùng skill tiktok-ai-video-studio, ghép file ghi âm thật này vào kịch bản vừa chốt và xuất MP4 9:16.`
- **Nhận về:** Video MP4 đã lọc tạp âm phòng thu (`EQ + Compressor + Loudnorm`) & tự cắt khớp từng cảnh (`silencedetect`).

### KB7 · Kiểm duyệt mù bằng 1 cuộc trò chuyện Claude độc lập thứ 2
- **Cần chuẩn bị:** 2 file `review/<slug>_blind_review_prompt.md` + `review/<slug>_contact_sheet.png` vừa xuất.
- **Thao tác:** Mở **1 chat Claude mới hoàn toàn** (0% lịch sử chung) → thả 2 file đó vào → nhận phán quyết độc lập `VERDICT: PASS` | `REVISE` | `BLOCK_NEED_USER_DECISION`.

---

## 4. Bảng Tra Nhanh Chọn Phong Cách Giọng AI (6 Gu Giọng)

| Mã phong cách | Mô tả | Hợp nhất với loại video |
| :--- | :--- | :--- |
| `tin_tuc` | Tin tức, rõ chữ, dứt khoát | Hướng dẫn app, TradingView, tài chính |
| `nhe_nhang` | Nhẹ nhàng, dịu dàng, gần gũi | Chia sẻ kinh nghiệm, mẹo sống, tâm sự |
| `tram_am` | Trầm ấm, điềm đạm, chuyên gia | Phân tích sâu, quản lý vốn, tư duy |
| `vui_nhon` | Hoạt ngôn, vui nhộn, năng lượng TikTok | Review nhanh, bắt trend, giải trí |
| `ke_chuyen` | Truyền cảm, sâu lắng | Storytelling, case study, bài học |
| `manh_me` | Mạnh mẽ, sắc bén, cảnh báo cao | Bóc sai lầm, cảnh báo rủi ro mất tiền |
