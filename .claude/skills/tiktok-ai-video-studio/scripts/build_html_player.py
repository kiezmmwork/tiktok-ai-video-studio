#!/usr/bin/env python3
"""
Creates a self-contained HTML5 video player (with embedded web-optimized MP4,
dynamic chapter jump buttons from active-project.json, and a 1-click MP4 download button).
"""
import base64
import json
import subprocess
import sys
from pathlib import Path


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>__TITLE__</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
</head>
<body class="bg-[var(--background)] text-[var(--foreground)] antialiased m-0 p-4 sm:p-6">
  <div class="max-w-4xl mx-auto space-y-5">
    <div class="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-[var(--border)]">
      <div>
        <div class="text-xs font-semibold uppercase tracking-wider text-[var(--muted-foreground)]">
          TikTok AI Video Studio · __VOICE_LABEL__
        </div>
        <h1 class="text-lg sm:text-xl font-bold mt-0.5">__TITLE__ (__DURATION_STR__)</h1>
      </div>
      <a
        id="downloadBtn"
        download="__DOWNLOAD_NAME__"
        href="#"
        class="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-xs sm:text-sm font-semibold bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 transition"
      >
        Tải video MP4
      </a>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-12 gap-5 items-start">
      <div class="md:col-span-6 flex justify-center">
        <div class="w-full max-w-[360px] rounded-2xl overflow-hidden bg-[var(--card)] border border-[var(--border)] shadow-lg p-2">
          <video id="player" controls playsinline preload="auto" class="w-full rounded-xl bg-black aspect-[9/16]"></video>
          <div id="statusMsg" class="text-xs text-[var(--muted-foreground)] text-center pt-2 pb-1">
            Đang tải trình phát...
          </div>
        </div>
      </div>

      <div class="md:col-span-6 space-y-4">
        <div class="rounded-2xl bg-[var(--card)] border border-[var(--border)] p-4 space-y-3">
          <div class="text-sm font-semibold">Chuyển nhanh từng phân cảnh</div>
          <div id="chapters" class="grid grid-cols-1 gap-2"></div>
        </div>
        <div class="rounded-2xl bg-[var(--card)] border border-[var(--border)] p-4 space-y-1.5 text-xs text-[var(--muted-foreground)]">
          <div class="text-sm font-semibold text-[var(--foreground)]">Thông số xuất bản</div>
          <div>• Bản gốc HD: <span class="font-mono text-[var(--foreground)]">1080×1920 · __FPS__fps · __ORIG_MB__ MB</span></div>
          <div>• Kênh / CTA: <span class="font-mono text-[var(--foreground)]">__HANDLE__</span></div>
          <div>• Giọng đọc: <span class="font-mono text-[var(--foreground)]">__VOICE_LABEL__</span></div>
        </div>
      </div>
    </div>
  </div>
  <script>
    const VIDEO_B64 = "__VIDEO_BASE64__";
    const CHAPTERS = __CHAPTERS_JSON__;
    const player = document.getElementById("player");
    const statusMsg = document.getElementById("statusMsg");
    const downloadBtn = document.getElementById("downloadBtn");
    const chaptersEl = document.getElementById("chapters");

    try {
      const bin = atob(VIDEO_B64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      const url = URL.createObjectURL(new Blob([bytes], { type: "video/mp4" }));
      player.src = url;
      downloadBtn.href = url;
      statusMsg.textContent = "Sẵn sàng — bấm Play để xem có tiếng";
    } catch (e) {
      statusMsg.textContent = "Lỗi giải mã video: " + e.message;
    }

    CHAPTERS.forEach((ch) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "w-full text-left px-3 py-2.5 rounded-lg text-xs font-medium bg-[var(--background)] border border-[var(--border)] hover:border-[var(--primary)] transition cursor-pointer";
      btn.textContent = ch.label;
      btn.addEventListener("click", () => {
        player.currentTime = ch.time;
        player.play().catch(() => {});
      });
      chaptersEl.appendChild(btn);
    });
  </script>
</body>
</html>
"""


def fmt_mmss(sec: float) -> str:
    m = int(sec // 60)
    s = int(round(sec % 60))
    return f"{m}:{s:02d}"


def build_player(mp4_path: Path, project_json: Path, out_html: Path):
    project = json.loads(project_json.read_text(encoding="utf-8"))
    tmp_web = out_html.parent / f".{out_html.stem}_web.mp4"

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(mp4_path),
            "-vf",
            "scale=480:854",
            "-c:v",
            "libx264",
            "-profile:v",
            "main",
            "-level",
            "3.1",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "27",
            "-preset",
            "fast",
            "-c:a",
            "aac",
            "-b:a",
            "80k",
            "-movflags",
            "+faststart",
            str(tmp_web),
        ],
        check=True,
    )

    b64 = base64.b64encode(tmp_web.read_bytes()).decode("ascii")
    tmp_web.unlink(missing_ok=True)

    chapters = []
    cursor_sec = 0.0
    for sc in project.get("scenes", []):
        badge = sc.get("stepBadge") or "MỞ ĐẦU"
        title = " ".join(sc.get("titleLines", []))
        chapters.append(
            {
                "time": round(cursor_sec, 2),
                "label": f"{fmt_mmss(cursor_sec)} — {badge}: {title}",
            }
        )
        cursor_sec += (sc.get("durationMs", 3500)) / 1000.0

    voice_cfg = project.get("voice", {})
    prov = voice_cfg.get("provider", "vieneu-rust")
    if prov == "custom-audio":
        voice_label = "Giọng thu âm thật (Whisper Auto-Sync)"
    elif prov == "vieneu-rust":
        voice_label = f"VieNeu-TTS-Rust 48kHz ({voice_cfg.get('voiceId', 'truc_ly')})"
    else:
        voice_label = f"Edge-TTS ({voice_cfg.get('voiceId', 'vi-VN-HoaiMyNeural')})"

    html = (
        HTML_TEMPLATE.replace("__TITLE__", project.get("title", "Video Demo"))
        .replace("__DURATION_STR__", f"{cursor_sec:.1f}s")
        .replace("__DOWNLOAD_NAME__", mp4_path.name)
        .replace("__FPS__", str(project.get("fps", 30)))
        .replace("__ORIG_MB__", f"{mp4_path.stat().st_size / 1024 / 1024:.1f}")
        .replace("__HANDLE__", project.get("channelHandle", "@kenh.ai"))
        .replace("__VOICE_LABEL__", voice_label)
        .replace("__CHAPTERS_JSON__", json.dumps(chapters, ensure_ascii=False))
        .replace("__VIDEO_BASE64__", b64)
    )
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")
    print(f"Built HTML5 player: {out_html} ({out_html.stat().st_size / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python3 scripts/build_html_player.py <input.mp4> <active-project.json> <out.html>")
        sys.exit(1)
    build_player(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
