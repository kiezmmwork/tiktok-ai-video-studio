# Schema & Modular Scene Types Reference

All video projects conform to `VideoProjectSchema` (`src/schema/videoSchema.ts`).

## Top-Level Project Structure

```json
{
  "id": "project-slug",
  "title": "Tiêu đề hiển thị trên trình phát",
  "channelHandle": "@kenhcuaban",
  "fps": 30,
  "width": 1080,
  "height": 1920,
  "voice": {
    "provider": "edge-tts",
    "voiceId": "vi-VN-HoaiMyNeural",
    "rate": "+14%",
    "whisperModel": "small",
    "enhanceAudio": true
  },
  "bgm": {
    "file": "audio/bgm_inspire.wav",
    "volume": 0.14
  },
  "scenes": []
}
```

### Voice Options
- `provider: "edge-tts"` (Free):
  - `voiceId`: `"vi-VN-HoaiMyNeural"` (nữ miền Bắc) hoặc `"vi-VN-NamMinhNeural"` (nam).
  - `rate`: `"+10%"` đến `"+18%"` (áp dụng qua FFmpeg `atempo`, giữ nguyên cao độ tự nhiên).
  - Hỗ trợ `ttsText` tùy chọn trên từng scene hoặc từ điển `VI_TTS_PHONETICS` trong `scripts/build_audio.py` để phát âm chuẩn từ tiếng Anh trong khi phụ đề vẫn giữ đúng chính tả.
- `provider: "custom-audio"` (Giọng thu âm thật):
  - Truyền đường dẫn file qua `voice.customAudioPath` hoặc tham số thứ 3 của `produce.sh`.
  - Hỗ trợ `.m4a`, `.mp3`, `.wav`, `.ogg`, `.aac`, `.mp4`, `.mov`.
  - Hoặc gắn riêng từng cảnh qua `scene.customAudioFile`.

## All 6 Visual Scene Types (`scene.visual.kind`)

### 1. `tv_chart_pan` (Biểu đồ nến TradingView động + Zoom Spotlight + Rung cảnh báo)
Dùng cho: Hook, Bước mở TradingView & zoom nút `Indicators`, Bước lưu bố cục (`Unnamed / Save`), Cảnh báo biểu đồ báo loạn.
```json
{
  "kind": "tv_chart_pan",
  "symbol": "XAUUSD",
  "symbolTitle": "Gold Spot / U.S. Dollar",
  "timeframe": "5m",
  "basePrice": 3605,
  "seed": 42,
  "showSignals": true,
  "noisySignals": false,
  "showLeftToolbar": true,
  "showPriceHeader": true,
  "panSpeed": 1.0,
  "zoomTarget": {
    "area": "indicators_btn",
    "startAtSec": 4.0,
    "scale": 1.8,
    "highlightColor": "gold"
  },
  "impactAtSec": 2.3
}
```
- `zoomTarget.area`: `"indicators_btn"` | `"save_layout"` | `"none"`.
- `noisySignals: true` tạo dày đặc nhãn Buy/Sell để minh họa chỉ báo mặc định chạy loạn.

### 2. `tv_indicator_search` (Màn hình gõ tìm kiếm chỉ báo)
```json
{
  "kind": "tv_indicator_search",
  "query": "RSI Divergence",
  "typingStartSec": 0.3,
  "typingDurationSec": 1.2
}
```

### 3. `tv_search_results` (Danh sách kết quả tìm kiếm — Cảnh báo trùng tên hoặc Spotlight tác giả)
- `mode: "multi_alert"`: Hiện lần lượt khung đỏ quanh các dòng `alertRows` (ví dụ `[0, 1, 2]`).
- `mode: "spotlight_pick"`: Làm tối nền, chiếu sáng duy nhất dòng `targetRow` + khung xanh lá quanh `author`.
```json
{
  "kind": "tv_search_results",
  "query": "UT Bot",
  "mode": "spotlight_pick",
  "targetRow": 0,
  "items": [
    { "name": "UT Bot Alerts", "author": "QuantNomad", "featured": true },
    { "name": "UT Bot", "author": "Yo_adriiiiaan" }
  ]
}
```

### 4. `tv_indicator_settings` (Highlight tên chỉ báo → Bật bảng cài đặt vector)
```json
{
  "kind": "tv_indicator_settings",
  "symbol": "XAUUSD",
  "symbolTitle": "Gold Spot / U.S. Dollar · 5 · OANDA",
  "indicatorLabel": "UT Bot Alerts 1 10",
  "modalTitle": "UT Bot Alerts",
  "openModalAtSec": 2.2,
  "fields": [
    { "label": "Key Value", "value": "2", "type": "input" },
    { "label": "ATR Period", "value": "10", "type": "input" },
    { "label": "Signals from Heikin Ashi Candles", "value": "", "type": "checkbox", "checked": false }
  ]
}
```

### 5. `screenshot_spotlight` (Mở rộng cho MỌI app/website khác bằng ảnh chụp màn hình thật)
Chép ảnh vào `public/images/<ten_anh>.png`, đặt `imageSrc: "images/<ten_anh>.png"`. Hệ thống sẽ tự zoom mượt vào `focusBox` và làm tối phần còn lại!
```json
{
  "kind": "screenshot_spotlight",
  "imageSrc": "images/binance_step1.png",
  "focusBox": { "xPct": 10, "yPct": 22, "wPct": 80, "hPct": 14, "color": "gold" },
  "zoomScale": 1.35,
  "startZoomSec": 0.8
}
```

### 6. `concept_cards` (Mở rộng cho video kiến thức, checklist, so sánh, mẹo vặt)
```json
{
  "kind": "concept_cards",
  "cards": [
    { "icon": "1%", "title": "Rủi ro tối đa 1% mỗi lệnh", "subtitle": "Bảo vệ tài khoản dài hạn", "accent": "gold" },
    { "icon": "SL", "title": "Luôn đặt Stop Loss", "subtitle": "Không gồng lỗ theo cảm tính", "accent": "red" }
  ]
}
```

## Available SFX Cues (`scene.sfx`)
`whoosh` | `pop` | `confetti` | `typing` | `alert` | `impact` | `click`

## Anti-Monotone Voice Delivery & Emphasis (`scene.delivery` — BẮT BUỘC cho ít nhất 3 cảnh)
Để giọng AI **KHÔNG đọc đều đều như robot**, hãy gắn thêm object `delivery` cho các cảnh quan trọng (Hook, Cảnh báo, Bước mấu chốt, CTA):
```json
"delivery": {
  "tone": "hook | clear | warning | excited | calm | story | cta",
  "speed": 1.10,
  "pauseBeforeMs": 200,
  "pauseAfterMs": 240,
  "emphasisWords": ["đừng bấm vội", "trùng tên"],
  "cueTag": "[hắng giọng]"
}
```
- **Cách biến thiên nhịp chuẩn (Anti-Monotone Pattern):**
  - **Cảnh 1 (Hook):** `tone: "hook"`, `speed: 1.08–1.11` (vào nhịp dứt khoát, nâng presence EQ nhẹ), nhấn `emphasisWords` ở lợi ích chính.
  - **Cảnh hướng dẫn (Steps):** `tone: "clear"`, `speed: 1.04–1.06` (rõ chữ, dễ theo dõi).
  - **Cảnh cảnh báo / Pattern Interrupt (`mood: "warning"`):** **Hạ tốc độ rõ rệt** `tone: "warning"`, `speed: 0.94–0.98`, thêm `pauseBeforeMs: 180–240` (ngừng 0.2s trước khi cảnh báo để người xem giật mình chú ý!) + `emphasisWords`.
  - **Cảnh Twist & CTA cuối:** `tone: "cta"`, `speed: 1.00–1.04`, `pauseBeforeMs: 160`, `pauseAfterMs: 500`.
- **inline `cueTag` (chỉ dùng tối đa 1–2 lần/video trên VieNeu v4 Cloud API, tự loại bỏ an toàn trên bản clone offline):** `[hắng giọng]`, `[ừm]`, `[thở dài]`, `[cười]`, `[shh]`.
- Bạn cũng có thể bọc từ cần nhấn bằng `**từ nhấn**` hoặc dấu `—` trong `narration` (engine tự tạo nhịp nghỉ nhỏ trước từ nhấn và tự xóa ký tự `**` khỏi phụ đề hiển thị!).

