# Hướng Dẫn Sử Dụng Skill `tiktok-ai-video-studio` (Tích Hợp Kho Giọng Offline 48 kHz & Clone Giọng)

Skill **`tiktok-ai-video-studio`** sản xuất tự động video dọc **1080×1920 (30fps, H.264 MP4)** kèm **Kho Giọng Offline (`VieNeu-TTS-Rust v0.2.8`)** — **miễn phí 100%, không cần API key, không bao giờ bị chặn mạng như Edge-TTS**, hỗ trợ chọn **33 giọng 3 miền** hoặc **clone & lưu vĩnh viễn giọng bạn muốn** để dùng đi dùng lại cho hàng trăm video.

---

## 1. Cài Đặt 1 Lần Duy Nhất Trên Máy (Chỉ Mất ~15 Giây)

```bash
# Tải file chạy VieNeu Rust (13–17 MB) + model Q8 GGUF (186 MB, 48 kHz) + bộ clone giọng vào ~/.tiktok-voice-bank/
bash scripts/setup_vieneu.sh q8
```
*(Nếu máy khỏe RAM ≥ 2 GB và muốn chất lượng FP32 gốc 343 MB, đổi `q8` thành `base`: `bash scripts/setup_vieneu.sh base`)*

---

## 2. Quản Lý Kho Giọng & Clone Giọng Dùng Đi Dùng Lại (`~/.tiktok-voice-bank/voices/`)

Toàn bộ giọng đã clone được lưu cục bộ trên máy bạn tại **`~/.tiktok-voice-bank/voices/<id>.json`** (mỗi giọng chỉ nặng **~17 KB**, tự tách biệt khỏi repo GitHub Public để bảo mật giọng độc quyền của bạn):

```bash
# Xem gợi ý nhanh: giọng đã clone + các giọng Nam/Nữ 3 miền tiêu biểu
python3 scripts/voice_bank.py suggest

# Lọc toàn bộ 33 giọng AI có sẵn (Bắc / Trung / Nam · nam / nu)
python3 scripts/voice_bank.py list --region Nam --gender nu

# Nghe thử bất kỳ giọng nào (33 giọng có sẵn hoặc giọng đã clone)
python3 scripts/voice_bank.py preview --voice truc_ly --out /tmp/nghe_thu.wav

# CLONE & LƯU VĨNH VIỄN 1 GIỌNG MỚI TỪ FILE AUDIO/VIDEO (chỉ cần đoạn nói rõ 3.5–5 giây!)
python3 scripts/voice_bank.py clone \
  --ref /duong/dan/mau_giong.m4a \
  --id giong_kenh_chinh \
  --name "Giọng Kênh Chính" \
  --start 0 --dur 4.5
# → Tự động cắt 4.5s, khử nhiễu, chấm điểm SECS (≥ 0.80 rất giống, 0.70–0.79 tốt) và lưu vào ~/.tiktok-voice-bank/voices/giong_kenh_chinh.json!

# Sao lưu / chuyển giọng đã clone sang máy tính khác (chỉ 1 file .zip vài trăm KB)
python3 scripts/voice_bank.py export --id giong_kenh_chinh --out giong_kenh_chinh.zip
python3 scripts/voice_bank.py import giong_kenh_chinh.zip

# Xóa 1 giọng đã clone
python3 scripts/voice_bank.py delete --id giong_kenh_chinh
```

> **Mẹo để điểm giống giọng SECS cao (≥ 0.75–0.85):** Chọn đoạn mẫu dài **3.5–5 giây** có 1 người nói rõ ràng, ít nhạc nền và ít vang phòng. Nếu file thu âm đã rất sạch trong phòng kín, thêm cờ `--no-denoise`.

---

## 3. Lệnh Tạo Video 1 Bước (Dùng Giọng Đã Clone / 33 Giọng 3 Miền / Giọng Thu Âm Thật)

```bash
# 1. Dùng giọng ĐÃ CLONE lưu sẵn trong Kho Giọng (chạy offline ~20s cho cả video 35s!)
bash scripts/produce.sh projects/ut-bot-demo.json out/ut-bot.mp4 --voice-profile giong_kenh_chinh

# 2. Dùng bất kỳ giọng nào trong 33 giọng AI 48 kHz (vd: truc_ly, mai_anh, hai_dang, thuy_dung, gia_huy, quang_son)
bash scripts/produce.sh projects/ut-bot-demo.json out/ut-bot.mp4 --voice-profile hai_dang

# 3. Ghép trực tiếp file thu âm thật 1 lượt của bạn (lọc ồn + faster-whisper tự tách cảnh)
bash scripts/produce.sh projects/ut-bot-demo.json out/ut-bot.mp4 --voice /duong/dan/ghi_am.m4a

# 4. Dùng Edge-TTS Online (khi cần đọc kịch bản tiếng Anh thuần)
bash scripts/produce.sh projects/ut-bot-demo.json out/ut-bot.mp4 --provider edge-tts --voice-profile en-US-AndrewNeural

# 5. Đóng gói Trình phát HTML5 xem có tiếng + nhảy từng cảnh + tải MP4
python3 scripts/build_html_player.py out/ut-bot.mp4 src/generated/active-project.json out/ut-bot_player.html
```

---

## 4. Mẫu Prompt Nhanh Trong Claude Code / Antigravity

* **Clone & lưu giọng mới vào Kho Giọng:**
  > `Dùng skill tiktok-ai-video-studio clone và lưu giúp tôi giọng từ file /duong/dan/mau_giong.m4a với mã giong_kenh_chinh, báo điểm SECS và tạo file nghe thử.`
* **Làm video dùng lại giọng đã clone:**
  > `/make-video projects/supertrend-ep1.json --voice-profile giong_kenh_chinh`
* **Để AI tự hỏi gợi ý chọn giọng Nam/Nữ 3 miền & định hướng video:**
  > `/make-video hướng dẫn cài chỉ báo RSI trên TradingView điện thoại`
