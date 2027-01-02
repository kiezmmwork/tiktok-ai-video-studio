# Bộ Test Case Nghiệm Thu Theo Kịch Bản (13 Kịch Bản · 28 Test Cases)

Tài liệu đặc tả bộ test case đầy đủ cho hệ thống 2 skill **`tiktok-script-research`** và **`tiktok-ai-video-studio`** (phiên bản Claude.ai Chat Web/Mobile — chạy từ 2 file `.zip` giải nén vào thư mục chỉ-đọc `chmod a-w`).

---

## Nhóm A — 7 Kịch Bản Chính Trong Playbook (`KB1` → `KB7`)

### KB1 · Làm trọn gói từ ý tưởng → Giọng AI 48 kHz → MP4 9:16
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB1-01` | Casting đủ 6 phong cách giọng AI | Gọi `claude_voice_engine.py cast` lần lượt với 6 style (`tin_tuc`, `nhe_nhang`, `tram_am`, `vui_nhon`, `ke_chuyen`, `manh_me`) | `rc=0` cả 6/6 style, mỗi style trả về `>= 1` giọng thật có ID & mô tả |
| `TC-KB1-02` | Nghe thử 4s giọng AI (`preview-cloud`) | `preview-cloud ban-mai out/audition.mp3` | `rc=0`, xuất `.mp3` > 10 KB + `_player.html` tự chứa (không crash kể cả khi hết quỹ free cloud!) |
| `TC-KB1-03` | Render 8 cảnh TradingView (`--auto-voice`) | `render_sandbox_video.py ut-bot-demo.json out/kb1.mp4 --auto-voice ban-mai` | Tự chạy Gate 1 PASS → Sinh 8 cảnh 48 kHz → Xuất MP4 9:16 → Tự chạy Gate 2 PASS (`>= 85/100`, `deadAir=[]`) |

### KB2 · Phòng Lab Clone & Bộ Giọng Clone (Tạo · Nghe A/B · Tinh Chỉnh · Tái Sử Dụng)
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB2-01` | Clone & Xuất Trình Nghe Thử A/B | `clone-preview sample.wav voices/giong_1 --name "Giọng Kênh 1"` | `rc=0`, `.json` 10–30 KB, `_preview.mp3` > 20 KB, `_player.html` chứa 2 thẻ `<audio>` (gốc + clone), `SECS >= 0.75` |
| `TC-KB2-02` | Tinh chỉnh cắt đoạn mẫu (`--start/--dur`) | `clone-preview long_sample.wav voices/giong_2 --start 2.0 --dur 4.5` | `rc=0`, cắt đúng từ giây 2.0, xuất hồ sơ `giong_2.json` riêng biệt, cập nhật `voice_bank.json` có đủ 2 giọng |
| `TC-KB2-03` | Quét Bộ Giọng nhiều profile (`bank-list`) | `bank-list voices/` | `rc=0`, phát hiện đủ cả `giong_1.json` và `giong_2.json` (không bỏ sót, không trùng lặp) |
| `TC-KB2-04` | Đọc câu tùy chỉnh & Render MP4 bằng giọng clone | `preview-profile giong_1.json` + `render_sandbox_video.py --voice-profile giong_1.json` | `rc=0`, MP3 nghe thử hợp lệ + MP4 đạt Gate 2 `>= 90/100`, `meanDb` trong `[-26, -10]` dB |

### KB3 · Phân tích đối thủ & Cổng Chặn AI Slop / Chính Sách (Gate 1)
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB3-01` | Chặn kịch bản rác AI Slop | Kịch bản chứa văn mẫu (*"trong thế giới ngày nay"*, *"hãy cùng khám phá"*, *"đóng vai trò quan trọng"*) + không có `delivery` | `rc=1`, `VERDICT: REVISE`, liệt kê đúng cụm AI Slop trong `blockingDefects` |
| `TC-KB3-02` | Chặn cam kết lợi nhuận & thiếu disclaimer tài chính | Kịch bản có *"chắc thắng"*, *"bao lãi"* và không có `disclaimer` | `rc=1`, `VERDICT: REVISE`, báo cả 2 lỗi chính sách TikTok |
| `TC-KB3-03` | Chặn thông tin chưa xác minh (Placeholder) | Kịch bản còn `[Cần bạn xác nhận]` hoặc `TODO` | `rc=1`, `VERDICT: REVISE`, chặn cứng không cho đi tiếp |
| `TC-KB3-04` | Chấp nhận kịch bản viết lại sạch & có điểm nhấn | `ut-bot-demo.json` (0 AI Slop, 4 mốc `delivery`, >= 3 chi tiết thật) | `rc=0`, `VERDICT: PASS`, `score >= 90/100` |

### KB4 · Chuỗi Series Open Loop & Sổ Chống Trùng Lặp (`content_bank.py`)
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB4-01` | Kiểm tra chủ đề mới & ghi sổ tại CWD | `content_bank.py check` → `add` (khi skill bị khóa read-only) | `rc=0`, báo `NEW`, tạo `research/content_bank.json` tại CWD (0 `PermissionError`) |
| `TC-KB4-02` | Phát hiện trùng lặp & khớp Open Loop | `content_bank.py check "Cài UT Bot trên điện thoại"` | `rc=0`, báo `HIGH DUPLICATE RISK` và khớp Open Loop `"SỬA UT BOT BÁO LOẠN"` |
| `TC-KB4-03` | Thêm Tập 2 & liệt kê chuỗi Open Loop | `add` Tập 2 → `content_bank.py open-loops` & `list` | `rc=0`, hiển thị đủ 2 tập và danh sách tập tiếp theo đang chờ làm |

### KB5 · Video Ngoài TradingView (`screenshot_spotlight` & `concept_cards`)
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB5-01` | Kiểm định template `general-tips-template.json` | `independent_audit.py audit-script general-tips-template.json` | `rc=0`, `VERDICT: PASS`, `score >= 85/100` |
| `TC-KB5-02` | Render `screenshot_spotlight` + `concept_cards` & kiểm tra chữ icon | Render MP4 + đo độ tương phản pixel bên trong ô icon của `concept_cards` | Gate 2 PASS **VÀ** độ lệch chuẩn pixel (`stddev`) trong ô icon `>= 25` (chứng minh chữ icon hiện rõ, không tàng hình!) |
| `TC-KB5-03` | Ảnh chụp `screenshot_spotlight` bị thiếu/sai path | `imageSrc: "khong_ton_tai.png"` → chạy render | Không crash Python/Pillow; hiển thị màn hình fallback an toàn |

### KB6 · Ghép Giọng Thu Âm Thật 1 Lượt (`--voice` + `silencedetect`)
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB6-01` | File thu âm sạch có khoảng nghỉ tự nhiên | `--voice clean_1take.wav` | `rc=0`, `silencedetect` phát hiện `>= 3` khoảng nghỉ, Gate 2 PASS (`deadAir=[]`) |
| `TC-KB6-02` | File thu âm có nhiễu nền liên tục (0 khoảng lặng) | Trộn nhiễu nền -20 dB vào file thu âm → chạy `--voice noisy_1take.wav` | `rc=0`, fallback chia theo tỷ lệ âm tiết chạy mượt không lỗi, Gate 2 PASS |

### KB7 · Kiểm Duyệt Mù Độc Lập (Independent Review Packets)
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB7-01` | Gói Blind Review cho Chat thứ 2 | Kiểm tra `*_blind_review_prompt.md` + `*_script_audit.json` | Đủ 4 câu hỏi phản biện, đầy đủ lời thoại + `delivery` từng cảnh, có phán quyết chuẩn |
| `TC-KB7-02` | Gói Visual Audit Contact Sheet 2×3 | Kiểm tra `*_contact_sheet.png` + `*_video_audit.json` | Ảnh PNG kích thước chuẩn, 6 khung hình đều không đen (`stddev >= 12`) |

---

## Nhóm B — 6 Kịch Bản Edge-Case & Rủi Ro Thực Tế Mới Định Nghĩa (`KB8` → `KB13`)

### KB8 · Lỗi Mạng, Chưa Bật Egress & Hết Quỹ VieNeu Cloud Free
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB8-01` | Mô phỏng mất kết nối mạng / chưa bật Egress | Gọi `claude_voice_engine.py status` với URL lỗi (mô phỏng sandbox chặn mạng) | Trả mã thoát `2` kèm hướng dẫn tiếng Việt 15s bật `Allow network egress` (không văng traceback!) |
| `TC-KB8-02` | Hết quỹ Free Cloud (`429 free_shared_quota_exhausted`) | Gọi `--auto-voice ban-mai` khi quỹ chung VieNeu đã hết | Tự động dự phòng mượt sang 33 giọng 48 kHz `VieNeu-TTS-Rust` offline (không chết luồng!) |

### KB9 · Dữ Liệu "Bẩn" Từ Người Dùng Điện Thoại
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB9-01` | Kịch bản có `**từ nhấn**`, `[hắng giọng]`, dấu `—` | Render bằng giọng clone + kiểm tra text gửi vào TTS & text hiện trên phụ đề | Phụ đề trên MP4 không còn ký tự `**` hay `[hắng giọng]`; TTS offline không đọc thành chữ `"hắng giọng"` |
| `TC-KB9-02` | Mẫu clone đầu vào là file video `.mp4` có 2s im lặng đầu | Tạo file `.mp4` (hình + 2s im lặng + 5s tiếng) → chạy `clone-preview` | `rc=0`, FFmpeg tự tách tiếng + cắt bỏ đoạn im lặng đầu + clone ra `.json` hợp lệ |
| `TC-KB9-03` | Phụ đề 6 từ tiếng Việt siêu dài (kiểm tra tràn pill) | Cụm `"Authenticator App TradingView QuantNomad thông số chuẩn"` | Chiều rộng chữ sau khi scale `<= 880 * S` (nằm gọn trong pill `940 * S`, không tràn viền!) |

### KB10 · Video Cực Ngắn (`15–20s`) & Video Dài Chuyên Sâu (`50–60s`, > 1000 Ký Tự)
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB10-01` | Video siêu ngắn 3 cảnh (~18s) | Kịch bản 3 cảnh (`~75` từ) → Gate 1 + Render `--no-voice` + Gate 2 | Gate 1 PASS (`>= 85`), Render & Gate 2 PASS |
| `TC-KB10-02` | Video chuyên sâu 10 cảnh (~55s, `> 1050` ký tự) | Kịch bản 10 cảnh vượt ngưỡng 1000 ký tự/lượt của VieNeu Free | Gate 1 không lỗi sai lệch, và kiểm tra kịch bản > 1000 ký tự có bị vỡ batch fallback không |

### KB11 · Chế Độ Bản Nháp (`--no-voice`) & Full HD (`--hd` 1080×1920)
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB11-01` | Render nháp nhanh `--no-voice` | `render_sandbox_video.py --no-voice` | `rc=0`, `< 35s`, MP4 `720x1280`, Gate 2 PASS (`>= 95/100`) |
| `TC-KB11-02` | Render Full HD `--hd` (`1080x1920`) | `render_sandbox_video.py --hd --no-voice` trên kịch bản 4 cảnh | `rc=0`, `ffprobe` xác nhận `1080x1920`, dung lượng `< 28 MB`, Gate 2 PASS |

### KB12 · Tên File Tiếng Việt Có Dấu Cách & Đóng Gói Skill
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB12-01` | Tên file đầu vào/ra có dấu tiếng Việt & khoảng trắng | `out/video hướng dẫn vàng 5m.mp4` | `rc=0`, FFmpeg & Gate 2 xử lý chuẩn không lỗi đường dẫn |
| `TC-KB12-02` | Tính đầy đủ tài liệu bên trong 2 file `.zip` | Kiểm tra danh sách file trong cả 2 `.zip` | Có đủ `SKILL.md`, `HUONG_DAN_SU_DUNG.md`, **`PLAYBOOK_KICH_BAN_SU_DUNG.md`**, `intent_95_protocol.md`, `independent_reviewer_rubric.md`, `< 200` files, `< 30 MB` |

### KB13 · Kiểm Định Chống Giọng Đều Đều, Khớp Phụ Đề & Zoom Thật
| ID | Tên Test Case | Đầu vào / Thao tác | Tiêu chí nghiệm thu (PASS) |
| :--- | :--- | :--- | :--- |
| `TC-KB13-01` | Độ chính xác mốc phụ đề khi có `pauseBeforeMs > 0` | Kiểm tra `sub[-1]["endMs"]` vs `dur_ms - pad_after` ở cảnh có `pauseBeforeMs = 200ms` | Không bị dịch tràn vượt `dur_ms - pad_after` (sai số `<= 25ms`) |
| `TC-KB13-02` | Hiệu ứng Zoom thật của `screenshot_spotlight` | So sánh vùng pixel quanh tâm `focusBox` ở `t=0.1s` (trước zoom) vs `t=1.5s` (sau zoom) khi `zoomScale=1.4` | Hình ảnh bên trong `focusBox` phải phóng to rõ rệt (khác biệt pixel `MAE > 8.0` ngay trong chính vùng `focusBox`, không chỉ tối vùng ngoài!) |
