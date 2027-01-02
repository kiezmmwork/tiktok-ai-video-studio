# Hướng Dẫn Dùng `tiktok-ai-video-studio` Trên Claude.ai Chat (100% Tự Động Trong Chat — Không Mở Web Ngoài)

> **Bạn không cần máy tính, không cần MCP, không cần mở bất kỳ website tạo giọng nào khác!** Claude tự tra cứu **700+ giọng AI 48 kHz tiếng Việt 3 miền**, tự sinh lời đọc từng cảnh (hoặc tự clone giọng từ đoạn 5 giây bạn thả vào chat), tự ghép 7 SFX + nhạc nền + phụ đề vàng và trả thẳng file **`.mp4` 9:16** để tải về điện thoại.

## Thiết Lập 1 Lần Duy Nhất Trong Claude.ai (15 Giây)
1. **Tải 2 Skill lên Claude.ai:** Vào **Settings → Capabilities → Skills → Upload skill** → tải 2 file `.zip` (`tiktok-script-research-claude.zip` & `tiktok-ai-video-studio-claude.zip`) và bật **ON**.
2. **Bật kết nối để Claude tự tạo giọng (chỉ làm 1 lần):**
   - Vào **Claude.ai → Settings → Capabilities → Code execution and file creation**
   - Bật **ON**: **`Allow network egress`**
   - Chọn **`All domains`** *(hoặc thêm `api.vieneu.io` cho 700+ giọng AI miễn phí; thêm `github.com`, `huggingface.co` nếu muốn Claude tự clone giọng ngay trong chat)*
   - Mở 1 cuộc trò chuyện mới → xong! Từ giờ bạn không bao giờ phải rời khỏi Claude.ai nữa!

## 4 Chế Độ Giọng Đọc Ngay Trong Khung Chat
1. **700+ Giọng AI 48 kHz 3 Miền Miễn Phí (Mặc định — Không cần tài khoản):** Claude tự gọi VieNeu v4 Free (`3.000` ký tự/ngày ≈ 3–4 video TikTok miễn phí mỗi ngày), tự gợi ý giọng Nam/Nữ Bắc–Trung–Nam và tự xuất tiếng + MP4 trong 1 lệnh!
2. **Clone Giọng Mới & Lưu Dùng Mãi Mãi Ngay Trong Chat:** Thả 1 file ghi âm/video 4–6 giây (giọng bạn hoặc giọng được cấp phép) vào khung chat → Claude tự clone, tự xuất file profile nhỏ **`~17 KB` (`my_voice.json`)** → bạn lưu file `17 KB` này vào **Claude Project Knowledge** → mọi video sau chỉ cần nhắn *"dùng giọng `my_voice.json`"* là Claude tự đọc!
3. **Dùng VieNeu API Key riêng (nếu bạn làm > 4 video/ngày):** Truyền key `vn_sk_...` hoặc dùng sẵn ID giọng `clone_...` trên tài khoản VieNeu của bạn.
4. **Ghép trực tiếp file ghi âm thật (~35s):** Thả file `.m4a` ghi âm vào chat → Claude tự lọc ồn phòng thu và cắt khớp từng cảnh.

## Mẫu Prompt Nhanh Trong Claude.ai Chat
- **Làm tự động trọn gói với giọng AI:**
  > `Dùng skill tiktok-ai-video-studio, làm video hướng dẫn cài chỉ báo SuperTrend trên TradingView điện thoại, đề xuất cho tôi 4 giọng nữ miền Bắc rồi xuất MP4 9:16 luôn, kênh @tenkenhcuaban.`
- **Clone giọng ngay trong chat & xuất video luôn:**
  > *(Đính kèm file giọng 5 giây vào chat)* `Dùng skill tiktok-ai-video-studio, clone giọng từ file này lưu thành my_voice.json rồi xuất luôn video MP4 9:16 cho kịch bản vừa chốt.`
- **Tái sử dụng giọng đã lưu trong Project:**
  > `Dùng skill tiktok-ai-video-studio, xuất video MP4 từ kịch bản vừa rồi bằng giọng my_voice.json đã lưu trong Project.`
