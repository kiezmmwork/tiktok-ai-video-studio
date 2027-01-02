#!/usr/bin/env python3
"""
Claude.ai Chat Auto-Voice & Cloned Voice Bank Engine (100% Python stdlib — ZERO external website visits!):
Lets Claude search 700+ Vietnamese 48 kHz AI voices, clone & immediately A/B preview voices
right inside Claude.ai Chat, manage a reusable multi-voice Cloned Voice Bank (~17 KB JSONs
saved in Claude Project Knowledge), and synthesize full per-scene audio for MP4 rendering.

Usage:
  # 1. Check VieNeu v4 Free API quota (no account / no API key)
  python3 scripts/claude_voice_engine.py status

  # 2. Search 700+ Vietnamese 48 kHz AI voices (male/female, North/Central/South)
  python3 scripts/claude_voice_engine.py search "nu mien bac"

  # 3. Preview any cloud AI voice (generates .mp3 + inline HTML5 player)
  python3 scripts/claude_voice_engine.py preview-cloud ban-mai out/preview_ban_mai.mp3 --text "Xin chào..."

  # 4. Clone a voice directly in chat + A/B preview (.json ~17KB + _preview.mp3 + _player.html + voice_bank.json)
  python3 scripts/claude_voice_engine.py clone-preview sample.m4a out/giong_cua_toi --name "Giọng Của Tôi" [--start 0 --dur 4.8]

  # 5. Test any custom sentence on a saved cloned voice profile (.json)
  python3 scripts/claude_voice_engine.py preview-profile giong_cua_toi.json out/test.mp3 --text "Câu thử mới..."

  # 6. Auto-discover all saved cloned voice profiles (scans CWD, /mnt/project, /mnt/user-data/uploads)
  python3 scripts/claude_voice_engine.py bank-list

  # 7. Synthesize all scenes of a project JSON
  python3 scripts/claude_voice_engine.py synth-project projects/ut-bot-demo.json out/.work/scene_audio --voice ban-mai
  python3 scripts/claude_voice_engine.py synth-project projects/ut-bot-demo.json out/.work/scene_audio --voice-profile giong_cua_toi.json
"""
import base64
from datetime import datetime, timezone
import html as html_lib
import json
import os
import platform
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

VIENEU_API_BASE = "https://api.vieneu.io/api/v1"
VIENEU_RUST_VERSION = os.environ.get("VIENEU_VERSION", "v0.2.8")
VIENEU_DEFAULT_MODEL = os.environ.get("VIENEU_MODEL", "q8")
DEFAULT_VOICE_ID = "ban-mai"
DEFAULT_USER_AGENT = "TikTokAIVideoStudio-ClaudeChat/2.0"

DEFAULT_PREVIEW_TEXT = (
    "Xin chào mọi người, đây là bản nghe thử giọng nói đã được nhân bản ngay trong Claude."
)

# Seamless Zero-Block mapping from VieNeu v4 Cloud IDs -> 33 built-in offline VieNeu-TTS-Rust 48 kHz presets
CLOUD_TO_RUST_PRESET_MAP = {
    "ban-mai": "mai_anh",
    "chau-thao": "mai_anh",
    "huyen-my": "truc_ly",
    "nho-ngot-ngao": "truc_ly",
    "duyen-ha-my": "thuy_dung",
    "mai-be-phuong": "kim_oanh",
    "bao-tram": "thuy_dung",
    "minh-ngoc": "kim_oanh",
    "man-nghi": "thuy_dung",
    "thien-minh": "thien_minh",
    "thai-duy-binh": "hai_dang",
    "bao-khanh": "hai_dang",
    "bao-long": "thien_minh",
    "dang-quan": "gia_huy",
    "the-anh": "minh_triet",
    "an-khang": "gia_huy",
    "adam-top-top": "gia_huy",
}


def _map_cloud_voice_to_rust_preset(voice_id: str | None) -> str:
    if not voice_id:
        return "mai_anh"
    key = voice_id.strip().lower()
    if key in CLOUD_TO_RUST_PRESET_MAP:
        return CLOUD_TO_RUST_PRESET_MAP[key]
    if "_" in key and not key.startswith("clone_"):
        return key
    if any(k in key for k in ("nam", "quan", "anh", "minh", "long", "khanh", "binh", "son", "huy", "adam")):
        return "gia_huy" if "nam" in key else "hai_dang"
    if any(k in key for k in ("trung", "hue")):
        return "ngoc_tran"
    if any(k in key for k in ("phuong", "duyen", "dung", "oanh", "tram", "vy", "ngan")):
        return "thuy_dung"
    return "truc_ly"

VI_TTS_PHONETICS = {
    "TradingView": "Trây đinh viu",
    "UT Bot Alerts": "U Tê Bót Ơ lớt",
    "UT Bot": "U Tê Bót",
    "SuperTrend": "Su pơ Tren",
    "Unnamed Save": "Ân nêm Xếp",
    "Key Value": "Ki Va liu",
    "Indicators": "In đi cây tờ",
    "Inputs": "In pút",
    "QuantNomad": "Quan Nô mát",
    "XAUUSD": "vàng ích a u",
    "BTCUSDT": "bít coi",
    "EURUSD": "ơ rô u ét đê",
    "ATR": "A Tê Rờ",
    "EMA": "E Mờ A",
    "RSI": "Rờ Ét I",
    "MACD": "Mờ A Xê Đê",
    "SL": "ét lờ",
    "TP": "tê pê",
    "Buy": "Bai",
    "Sell": "Seo",
    "Free": "miễn phí",
    "App Store": "Áp Xto",
    "CH Play": "Xê Hát Pờ lây",
    "CapCut": "Cáp Cắt",
    "TikTok": "Tích Tốc",
    "YouTube": "Diu Túp",
    "ChatGPT": "Chát Gi Pi Ti",
    "Claude": "Clót",
}

EGRESS_HELP_MSG = """
====================================================================
KHÔNG KẾT NỐI ĐƯỢC MẠNG TỪ CONTAINER CLAUDE.AI
====================================================================
Để Claude TỰ TẠO GIỌNG & CLONE GIỌNG trực tiếp ngay trong khung chat
(không cần bạn mở web ngoài), chỉ cần bật 1 công tắc DUY NHẤT 1 lần (15 giây):
  1. Vào Claude.ai → Settings → Capabilities → Code execution and file creation
  2. Bật ON: "Allow network egress"
  3. Chọn "All domains" (hoặc thêm: api.vieneu.io, github.com, huggingface.co)
  4. Mở đoạn chat mới và chạy lại!
====================================================================
""".strip()


def normalize_vi_phonetics(text: str) -> str:
    out = text
    for term in sorted(VI_TTS_PHONETICS.keys(), key=len, reverse=True):
        pattern = re.compile(rf"(?<!\w){re.escape(term)}(?!\w)", re.IGNORECASE)
        out = pattern.sub(VI_TTS_PHONETICS[term], out)
    return re.sub(r"\s+", " ", out).strip()


VALID_VIENEU_V4_CUES = {"[cười]", "[thở dài]", "[hắng giọng]", "[ừm]", "[uhm]", "[um]", "[shh]"}

VOICE_CAST_STYLES = {
    "nhe_nhang": "nhẹ nhàng dịu dàng tự nhiên",
    "tram_am": "trầm ấm truyền cảm",
    "tin_tuc": "tin tức rõ ràng chuẩn giọng",
    "vui_nhon": "vui nhộn tiktok hoạt ngôn",
    "ke_chuyen": "kể chuyện sách nói truyền cảm",
    "manh_me": "mạnh mẽ review dứt khoát",
}


def resolve_scene_delivery(sc: dict, idx: int, total_scenes: int, base_speed: float = 1.06) -> dict:
    """Resolve dynamic per-scene prosody so AI voice never sounds flat/monotone."""
    deliv = dict(sc.get("delivery") or {})
    tone = str(deliv.get("tone") or "").lower().strip()
    if not tone:
        if idx == 0 or sc.get("hookTitleStyle"):
            tone = "hook"
        elif sc.get("mood") == "warning":
            tone = "warning"
        elif sc.get("endCard") or idx == total_scenes - 1:
            tone = "cta"
        else:
            tone = "clear"

    # Dynamic speed variation per emotional beat (clamped to natural human range 0.88-1.18)
    if deliv.get("speed") is not None:
        spd = float(deliv["speed"])
    else:
        mult = {
            "hook": 1.03,
            "excited": 1.05,
            "clear": 1.00,
            "warning": 0.93,
            "calm": 0.94,
            "story": 0.95,
            "cta": 0.98,
        }.get(tone, 1.00)
        spd = base_speed * mult
    spd = max(0.88, min(1.18, round(spd, 2)))

    pause_before = int(deliv.get("pauseBeforeMs", 180 if tone == "warning" else 0))
    pause_after = int(
        deliv.get("pauseAfterMs", 500 if idx == total_scenes - 1 else (220 if tone == "warning" else 140))
    )
    emphasis_words = list(deliv.get("emphasisWords") or sc.get("emphasisWords") or [])
    cue_tag = str(deliv.get("cueTag") or "").strip()

    return {
        "tone": tone,
        "speed": spd,
        "pauseBeforeMs": max(0, min(600, pause_before)),
        "pauseAfterMs": max(80, min(900, pause_after)),
        "emphasisWords": emphasis_words,
        "cueTag": cue_tag,
    }


def sculpt_scene_prosody(narration: str, delivery: dict, supports_cue_tags: bool = True) -> str:
    """Turn emphasisWords, **bold**, and optional cueTag into natural spoken phrasing for TTS."""
    txt = narration.strip()
    # Extract inline **word** emphasis markers cleanly
    bold_hits = re.findall(r"\*\*([^*]+)\*\*", txt)
    txt = re.sub(r"\*\*([^*]+)\*\*", r"\1", txt)

    all_emph = list(delivery.get("emphasisWords") or []) + bold_hits
    # Add subtle micro-pause before emphasized punch words if mid-sentence without punctuation
    for kw in all_emph:
        kw_s = str(kw).strip()
        if not kw_s:
            continue
        pat = re.compile(rf"(?<![.!?,;—–:\n])\s+({re.escape(kw_s)})", re.IGNORECASE)
        txt = pat.sub(r", \1", txt, count=1)

    # Normalize em-dash to natural comma breath
    txt = txt.replace(" — ", ", ").replace("—", ", ")
    txt = normalize_vi_phonetics(txt)

    # Strip any bracketed tags unless explicitly supported by VieNeu v4 Cloud API
    cue = delivery.get("cueTag", "")
    if supports_cue_tags:
        if cue and cue.lower() in VALID_VIENEU_V4_CUES and cue.lower() not in txt.lower():
            txt = f"{cue} {txt}"
    else:
        txt = re.sub(r"\[[^\]]{1,24}\]\s*", "", txt).strip()

    return re.sub(r"\s+,", ",", re.sub(r"\s+", " ", txt)).strip()


def _http_request(
    url: str,
    method: str = "GET",
    payload: dict | None = None,
    api_key: str | None = None,
    timeout: int = 45,
) -> tuple[int, dict, bytes]:
    headers = {"User-Agent": DEFAULT_USER_AGENT}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json; charset=utf-8"
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key.strip()}"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, dict(resp.headers.items()), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers.items()), e.read()
    except urllib.error.URLError as e:
        raise ConnectionError(f"Network unreachable ({url}): {e.reason}") from e


def _run_with_hard_timeout(
    cmd: list[str], env: dict | None = None, timeout: int = 35
) -> tuple[int, str, str, bool]:
    """Run subprocess in its own process group and SIGKILL the entire group on timeout."""
    p = subprocess.Popen(
        cmd,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    try:
        out, err = p.communicate(timeout=timeout)
        return p.returncode, out or "", err or "", False
    except subprocess.TimeoutExpired:
        try:
            os.killpg(os.getpgid(p.pid), signal.SIGKILL)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
        try:
            out, err = p.communicate(timeout=5)
        except Exception:
            out, err = "", ""
        return 124, out or "", err or "", True


def _probe_audio_duration_sec(path: Path) -> float:
    try:
        rc, out, _, _ = _run_with_hard_timeout(
            [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", str(path),
            ],
            timeout=15,
        )
        return float(out.strip()) if rc == 0 and out.strip() else 0.0
    except Exception:
        return 0.0


def _ensure_wav_48k_mono(src: Path, dst: Path, tone: str = "clear"):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if tone in ("hook", "warning", "excited"):
        af = "highpass=f=75,equalizer=f=3000:width_type=o:width=1.2:g=1.6,loudnorm=I=-15.5:TP=-1.5:LRA=10"
    elif tone in ("calm", "story"):
        af = "highpass=f=65,equalizer=f=220:width_type=o:width=1.2:g=1.2,loudnorm=I=-16.5:TP=-1.5:LRA=11"
    else:
        af = "highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11"
    rc, _, err, timed_out = _run_with_hard_timeout(
        [
            "ffmpeg", "-nostdin", "-y", "-loglevel", "error",
            "-i", str(src),
            "-af", af,
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
            str(dst),
        ],
        timeout=30,
    )
    if timed_out or rc != 0:
        raise RuntimeError(f"ffmpeg 48k conversion failed (rc={rc}, timeout={timed_out}): {err}")


def _wav_to_mp3(src_wav: Path, dst_mp3: Path, bitrate: str = "128k"):
    dst_mp3.parent.mkdir(parents=True, exist_ok=True)
    rc, _, err, timed_out = _run_with_hard_timeout(
        [
            "ffmpeg", "-nostdin", "-y", "-loglevel", "error",
            "-i", str(src_wav),
            "-ar", "44100", "-ac", "1", "-c:a", "libmp3lame", "-b:a", bitrate,
            str(dst_mp3),
        ],
        timeout=30,
    )
    if timed_out or rc != 0:
        raise RuntimeError(f"ffmpeg mp3 conversion failed (rc={rc}, timeout={timed_out}): {err}")


def build_voice_preview_html(
    out_html: Path,
    title: str,
    subtitle: str,
    cloned_mp3: Path,
    preview_text: str,
    orig_mp3: Path | None = None,
    secs_score: float | None = None,
    profile_filename: str | None = None,
):
    """Build a compact self-contained HTML5 Audio A/B Comparison & Preview Card for Claude.ai Chat."""
    cloned_b64 = base64.b64encode(cloned_mp3.read_bytes()).decode("ascii")
    orig_block = ""
    if orig_mp3 and orig_mp3.exists():
        orig_b64 = base64.b64encode(orig_mp3.read_bytes()).decode("ascii")
        orig_block = f"""
        <div class="card">
          <div class="row">
            <span class="badge badge-muted">GIỌNG GỐC (ĐOẠN MẪU)</span>
            <span class="hint">Đối chiếu trực tiếp</span>
          </div>
          <audio controls preload="auto" src="data:audio/mpeg;base64,{orig_b64}"></audio>
        </div>
        """

    secs_html = ""
    if secs_score is not None:
        if secs_score >= 0.80:
            s_cls, s_lbl = "badge-green", f"SECS {secs_score:.3f} · RẤT GIỐNG — Sẵn sàng sản xuất"
        elif secs_score >= 0.70:
            s_cls, s_lbl = "badge-gold", f"SECS {secs_score:.3f} · TỐT — Dùng tốt cho TikTok"
        else:
            s_cls, s_lbl = "badge-red", f"SECS {secs_score:.3f} · THẤP — Nên thử cắt đoạn mẫu sạch hơn"
        secs_html = f'<div class="secs"><span class="badge {s_cls}">{html_lib.escape(s_lbl)}</span></div>'

    save_tip = ""
    if profile_filename:
        save_tip = f"""
        <div class="tip">
          <strong>Cách lưu vào Bộ Giọng Clone để dùng mãi mãi:</strong><br/>
          1. Bấm tải file <code>{html_lib.escape(profile_filename)}</code> (~17 KB) ngay trong khung chat.<br/>
          2. Thả vào <b>Claude Project → Project Knowledge</b> → mọi video sau chỉ cần nhắn <i>"dùng giọng {html_lib.escape(profile_filename)}"</i>!
        </div>
        """

    doc = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{html_lib.escape(title)}</title>
<style>
  :root {{ --bg:#0b1220; --card:#131c31; --ink:#f8fafc; --muted:#94a3b8; --gold:#facc15; --green:#22c55e; --red:#ef4444; }}
  * {{ box-sizing:border-box; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; }}
  body {{ margin:0; padding:18px; background:var(--bg); color:var(--ink); display:flex; justify-content:center; }}
  .wrap {{ width:100%; max-width:520px; }}
  h1 {{ font-size:20px; margin:0 0 4px; color:#fff; }}
  .sub {{ font-size:13px; color:var(--muted); margin:0 0 12px; }}
  .secs {{ margin:0 0 14px; }}
  .card {{ background:var(--card); border:1px solid rgba(255,255,255,.1); border-radius:14px; padding:14px; margin-bottom:12px; }}
  .card-hl {{ border-color:rgba(250,204,21,.45); box-shadow:0 6px 24px rgba(0,0,0,.35); }}
  .row {{ display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:10px; }}
  .badge {{ display:inline-block; font-size:11px; font-weight:700; padding:4px 9px; border-radius:999px; letter-spacing:.02em; }}
  .badge-gold {{ background:var(--gold); color:#0b1220; }}
  .badge-green {{ background:var(--green); color:#052e16; }}
  .badge-red {{ background:var(--red); color:#fff; }}
  .badge-muted {{ background:rgba(148,163,184,.2); color:#e2e8f0; }}
  .hint {{ font-size:12px; color:var(--muted); }}
  audio {{ width:100%; height:42px; }}
  .script {{ font-size:13px; line-height:1.5; color:#cbd5e1; margin-top:10px; padding-top:10px; border-top:1px dashed rgba(255,255,255,.12); }}
  .tip {{ background:rgba(59,130,246,.12); border:1px solid rgba(59,130,246,.35); border-radius:12px; padding:12px; font-size:12.5px; line-height:1.55; color:#dbeafe; }}
  code {{ background:rgba(15,23,42,.8); padding:2px 6px; border-radius:6px; color:var(--gold); }}
</style>
</head>
<body>
  <div class="wrap">
    <h1>{html_lib.escape(title)}</h1>
    <p class="sub">{html_lib.escape(subtitle)}</p>
    {secs_html}
    {orig_block}
    <div class="card card-hl">
      <div class="row">
        <span class="badge badge-gold">GIỌNG AI NGHE THỬ (48 kHz)</span>
        <span class="hint">Bấm Play để nghe ngay</span>
      </div>
      <audio controls preload="auto" src="data:audio/mpeg;base64,{cloned_b64}"></audio>
      <div class="script"><b>Câu đọc thử:</b> "{html_lib.escape(preview_text)}"</div>
    </div>
    {save_tip}
  </div>
</body>
</html>
"""
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(doc, encoding="utf-8")


def cmd_status(api_key: str | None = None) -> int:
    try:
        status, _, body = _http_request(f"{VIENEU_API_BASE}/free", timeout=15)
    except ConnectionError as e:
        print(f"✗ {e}\n{EGRESS_HELP_MSG}")
        return 2
    if status != 200:
        print(f"✗ VieNeu Free API status HTTP {status}: {body.decode('utf-8', errors='replace')[:300]}")
        return 1
    data = json.loads(body.decode("utf-8"))
    rem = data.get("remaining", {})
    lim = data.get("limits", {})
    print("✓ VieNeu v4 Free API READY (không cần tài khoản / không cần API key):")
    print(f"  - Còn lại hôm nay : {rem.get('characters', '?')}/{lim.get('characters_per_day', '?')} ký tự | {rem.get('requests', '?')}/{lim.get('requests_per_day', '?')} lượt")
    print(f"  - Giới hạn mỗi lượt: {lim.get('characters_per_request', 1000)} ký tự (~1 video TikTok 35-45s)")
    print(f"  - Reset lúc       : {data.get('reset_at', '00:00 UTC+7')}")
    if api_key:
        print("  - API key         : ĐÃ CẤP (sẽ dùng /api/v1/audio/speech + giọng clone_...)")
    return 0


def cmd_search(query: str = "", limit: int = 8, api_key: str | None = None) -> int:
    try:
        if api_key:
            status, _, body = _http_request(f"{VIENEU_API_BASE}/voices?engine=v4", api_key=api_key, timeout=20)
            if status == 200:
                payload = json.loads(body.decode("utf-8"))
                all_v = payload.get("voices", payload if isinstance(payload, list) else [])
                cloned = [v for v in all_v if str(v.get("id", "")).startswith("clone_")]
                if cloned:
                    print(f"=== Giọng Đã Clone Trên Cloud ({len(cloned)}) ===")
                    for v in cloned[:10]:
                        print(f"  - {v.get('id'):<24} | {v.get('name', '')} | {v.get('description', 'Cloned voice')}")
                    print("")
        qs = urllib.parse.urlencode({"q": query, "limit": str(limit)}) if query else urllib.parse.urlencode({"limit": str(limit)})
        status, _, body = _http_request(f"{VIENEU_API_BASE}/free/voices?{qs}", timeout=20)
    except ConnectionError as e:
        print(f"✗ {e}\n{EGRESS_HELP_MSG}")
        return 2

    if status != 200:
        print(f"✗ Voice search failed (HTTP {status}): {body.decode('utf-8', errors='replace')[:300]}")
        return 1

    data = json.loads(body.decode("utf-8"))
    voices = data.get("voices", [])
    total = data.get("total", len(voices))
    label = f"'{query}'" if query else "Khuyên dùng mặc định"
    print(f"=== VieNeu v4 — Tìm thấy {total} giọng khớp {label} (hiển thị {len(voices)}) ===")
    for i, v in enumerate(voices, 1):
        print(f"  {i:>2}. {v.get('id',''):<22} | {v.get('name',''):<18} | {v.get('description','')}")
    return 0


def cmd_cast(
    gender: str = "",
    region: str = "",
    style: str = "",
    limit: int = 6,
    api_key: str | None = None,
) -> int:
    """Structured voice casting: maps gender + region + tone style to live VieNeu v4 voices."""
    g_map = {"nam": "nam", "male": "nam", "nu": "nữ", "nữ": "nữ", "female": "nữ"}
    r_map = {"bac": "miền Bắc", "bắc": "miền Bắc", "north": "miền Bắc",
             "nam": "miền Nam", "south": "miền Nam",
             "trung": "miền Trung", "central": "miền Trung"}
    parts = []
    if gender.lower() in g_map:
        parts.append(g_map[gender.lower()])
    if region.lower() in r_map:
        parts.append(r_map[region.lower()])
    st_key = style.lower().replace("-", "_").strip()
    if st_key in VOICE_CAST_STYLES:
        parts.append(VOICE_CAST_STYLES[st_key])
    elif style.strip():
        parts.append(style.strip())
    q = " ".join(parts).strip()
    print(f"==> Voice Casting query: '{q or 'recommended'}'")
    return cmd_search(query=q, limit=limit, api_key=api_key)


def _synth_cloud_one(
    text: str,
    voice_id: str,
    out_wav: Path,
    speed: float = 1.06,
    api_key: str | None = None,
    tone: str = "clear",
) -> tuple[bool, str, dict]:
    if api_key:
        url = f"{VIENEU_API_BASE}/audio/speech"
        payload = {
            "model": "vieneu-v4",
            "input": text,
            "voice": voice_id or DEFAULT_VOICE_ID,
            "response_format": "wav",
            "speed": speed,
        }
    else:
        url = f"{VIENEU_API_BASE}/free/audio/speech"
        payload = {
            "input": text,
            "voice": voice_id or DEFAULT_VOICE_ID,
            "response_format": "wav",
            "speed": speed,
        }

    status, headers, body = _http_request(url, method="POST", payload=payload, api_key=api_key, timeout=60)
    if status != 200:
        err_txt = body.decode("utf-8", errors="replace")
        try:
            err_obj = json.loads(err_txt).get("error", {})
            code = err_obj.get("code") or err_obj.get("type") or f"http_{status}"
            msg = err_obj.get("message_vi") or err_obj.get("message") or err_txt[:220]
            return False, f"{code}: {msg}", headers
        except Exception:
            return False, f"HTTP {status}: {err_txt[:220]}", headers

    raw_tmp = out_wav.with_suffix(".raw.wav")
    raw_tmp.parent.mkdir(parents=True, exist_ok=True)
    raw_tmp.write_bytes(body)
    _ensure_wav_48k_mono(raw_tmp, out_wav, tone=tone)
    raw_tmp.unlink(missing_ok=True)
    return True, "ok", headers


def _is_cloud_quota_error(msg: str) -> bool:
    low = msg.lower()
    return any(
        k in low
        for k in (
            "free_shared_quota_exhausted",
            "free_quota_exhausted",
            "free_quota_insufficient",
            "free_sign_in_required",
            "free_unavailable",
            "free_rate_limited",
            "http 429",
            "http 403",
        )
    )


def _synth_rust_preset_one(
    text: str,
    preset_id: str,
    out_wav: Path,
    speed: float = 1.06,
    tone: str = "clear",
    model: str = VIENEU_DEFAULT_MODEL,
):
    bin_p, home = _find_or_bootstrap_vieneu_rust(model=model)
    env = os.environ.copy()
    env["VIENEU_HOME"] = str(home)
    raw_wav = out_wav.with_suffix(".raw.wav")
    raw_wav.parent.mkdir(parents=True, exist_ok=True)
    last_err = ""
    for attempt in range(2):
        rc, out, err, timed_out = _run_with_hard_timeout(
            [
                str(bin_p), "speak",
                "--model", model,
                "-v", preset_id,
                "--speed", f"{speed:.2f}",
                "-t", text,
                "-o", str(raw_wav),
            ],
            env=env,
            timeout=35,
        )
        if not timed_out and rc == 0 and raw_wav.exists():
            _ensure_wav_48k_mono(raw_wav, out_wav, tone=tone)
            raw_wav.unlink(missing_ok=True)
            return
        last_err = f"timeout 35s on attempt {attempt + 1}" if timed_out else f"exit {rc}: {out}\n{err}"
        raw_wav.unlink(missing_ok=True)
    raise RuntimeError(f"VieNeu-TTS-Rust preset '{preset_id}' failed: {last_err}")


def cmd_preview_cloud(
    voice_id: str,
    out_mp3: Path,
    text: str | None = None,
    speed: float = 1.06,
    api_key: str | None = None,
) -> int:
    sample_text = text or "Xin chào mọi người, đây là bản nghe thử giọng đọc AI 48 kilohertz cho kênh TikTok của bạn."
    norm_text = normalize_vi_phonetics(sample_text)
    used_label = f"VieNeu v4 Cloud ({voice_id})"
    with tempfile.TemporaryDirectory() as td:
        tmp_wav = Path(td) / "preview.wav"
        try:
            ok, msg, _ = _synth_cloud_one(norm_text, voice_id, tmp_wav, speed=speed, api_key=api_key)
        except ConnectionError as e:
            print(f"✗ {e}\n{EGRESS_HELP_MSG}")
            return 2
        if not ok:
            if not api_key and _is_cloud_quota_error(msg):
                rust_preset = _map_cloud_voice_to_rust_preset(voice_id)
                print(f"⚠ VieNeu Free Cloud tạm hết quỹ chung ({msg.split(':')[0]}) → Tự động chuyển sang giọng 48 kHz offline '{rust_preset}' (miễn phí không giới hạn)!")
                _synth_rust_preset_one(norm_text, rust_preset, tmp_wav, speed=speed, tone="clear")
                used_label = f"VieNeu-TTS-Rust 48 kHz Offline ({rust_preset} — dự phòng từ {voice_id})"
            else:
                print(f"✗ Cloud preview failed: {msg}")
                return 1
        _wav_to_mp3(tmp_wav, out_mp3)

    out_html = out_mp3.with_name(f"{out_mp3.stem}_player.html")
    build_voice_preview_html(
        out_html=out_html,
        title=f"Nghe thử giọng AI: {voice_id}",
        subtitle=f"{used_label} · Sẵn sàng xuất video MP4 9:16",
        cloned_mp3=out_mp3,
        preview_text=sample_text,
    )
    print("✓ AI voice preview ready:")
    print(f"  - Engine      : {used_label}")
    print(f"  - Audio MP3   : {out_mp3} ({out_mp3.stat().st_size/1024:.1f} KB)")
    print(f"  - HTML Player : {out_html} ({out_html.stat().st_size/1024:.1f} KB)")
    return 0


def _find_or_bootstrap_vieneu_rust(model: str = VIENEU_DEFAULT_MODEL) -> tuple[Path, Path]:
    """Locate installed VieNeu-TTS-Rust binary or auto-bootstrap into /tmp/vieneu_sandbox_cache."""
    candidates = []
    if os.environ.get("VIENEU_HOME"):
        candidates.append(Path(os.environ["VIENEU_HOME"]).expanduser())
    candidates.extend([
        Path.home() / ".tiktok-voice-bank",
        Path("/tmp/vieneu_sandbox_cache"),
    ])
    for home in candidates:
        bin_p = home / "bin" / "vieneu"
        if bin_p.is_file() and os.access(bin_p, os.X_OK):
            models_dir = home / "models"
            has_model = any(models_dir.rglob("*.gguf")) if models_dir.exists() else False
            has_enc = any("encoder" in p.name.lower() for p in models_dir.rglob("*.onnx")) if models_dir.exists() else False
            if has_model and has_enc:
                return bin_p, home

    home = Path("/tmp/vieneu_sandbox_cache")
    bin_dir = home / "bin"
    bin_p = bin_dir / "vieneu"
    bin_dir.mkdir(parents=True, exist_ok=True)
    (home / "models").mkdir(parents=True, exist_ok=True)
    (home / "voices").mkdir(parents=True, exist_ok=True)

    sys_os = platform.system().lower()
    arch = platform.machine().lower()
    asset_map = {
        ("linux", "x86_64"): "vieneu-linux-x86_64.tar.gz",
        ("linux", "amd64"): "vieneu-linux-x86_64.tar.gz",
        ("linux", "aarch64"): "vieneu-linux-arm64.tar.gz",
        ("linux", "arm64"): "vieneu-linux-arm64.tar.gz",
        ("darwin", "arm64"): "vieneu-macos-arm64.tar.gz",
        ("darwin", "x86_64"): "vieneu-macos-x86_64.tar.gz",
    }
    asset = asset_map.get((sys_os, arch))
    if not asset:
        raise RuntimeError(f"Unsupported platform for VieNeu-TTS-Rust: {sys_os}/{arch}")

    if not bin_p.is_file():
        url = f"https://github.com/vuisme/VieNeu-TTS-Rust/releases/download/{VIENEU_RUST_VERSION}/{asset}"
        print(f"==> Downloading VieNeu-TTS-Rust ({VIENEU_RUST_VERSION} / {asset}) into {home}...")
        try:
            with tempfile.TemporaryDirectory() as td:
                arc = Path(td) / asset
                req = urllib.request.Request(url, headers={"User-Agent": DEFAULT_USER_AGENT})
                with urllib.request.urlopen(req, timeout=120) as resp:
                    arc.write_bytes(resp.read())
                with tarfile.open(arc, "r:gz") as tf:
                    tf.extractall(td)
                found = next(Path(td).rglob("vieneu"), None)
                if not found:
                    raise RuntimeError(f"Binary 'vieneu' not found inside {asset}")
                shutil.copy2(found, bin_p)
                bin_p.chmod(0o755)
                for jf in Path(td).rglob("*.json"):
                    dst_j = home / jf.name
                    if not dst_j.exists():
                        shutil.copy2(jf, dst_j)
        except urllib.error.URLError as e:
            raise RuntimeError(f"Cannot download VieNeu-TTS-Rust ({e.reason}).\n\n{EGRESS_HELP_MSG}") from e

    env = os.environ.copy()
    env["VIENEU_HOME"] = str(home)
    print(f"==> Downloading VieNeu model '{model}' + voice cloning encoder (cached for this chat session)...")
    subprocess.run([str(bin_p), "download", "--model", model, "--with-clone"], env=env, check=True)
    return bin_p, home


def _extract_clean_ref_clip(sample_audio: Path, dst_wav: Path, start_sec: float = 0.0, dur_sec: float = 4.8) -> float:
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    src_dur = _probe_audio_duration_sec(sample_audio)
    safe_start = max(0.0, start_sec)
    if src_dur > 0 and safe_start > max(0.0, src_dur - 2.4):
        safe_start = max(0.0, src_dur - min(dur_sec, max(2.4, src_dur * 0.7)))

    def _run_cut(with_silence_trim: bool) -> tuple[int, str, bool]:
        af = (
            "highpass=f=80,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.08,"
            "afade=t=in:d=0.05,loudnorm=I=-16:TP=-1.5:LRA=11"
            if with_silence_trim
            else "highpass=f=80,afade=t=in:d=0.05,loudnorm=I=-16:TP=-1.5:LRA=11"
        )
        cmd = ["ffmpeg", "-nostdin", "-y", "-loglevel", "error"]
        if safe_start > 0:
            cmd.extend(["-ss", f"{safe_start:.2f}"])
        cmd.extend([
            "-i", str(sample_audio),
            "-t", f"{dur_sec:.2f}",
            "-af", af,
            "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le",
            str(dst_wav),
        ])
        rc, _, err, timed_out = _run_with_hard_timeout(cmd, timeout=25)
        return rc, err, timed_out

    rc, err, timed_out = _run_cut(with_silence_trim=True)
    if timed_out or rc != 0 or _probe_audio_duration_sec(dst_wav) < 1.2:
        rc2, err2, timed_out2 = _run_cut(with_silence_trim=False)
        if timed_out2 or rc2 != 0:
            raise RuntimeError(f"ffmpeg ref clip extraction failed (rc={rc2}, timeout={timed_out2}): {err2 or err}")
    return safe_start


def _update_voice_bank_ledger(
    bank_path: Path,
    voice_id: str,
    display_name: str,
    profile_json: Path,
    secs_score: float | None,
    source_file: str,
):
    bank = {"version": 1, "profiles": []}
    if bank_path.exists():
        try:
            bank = json.loads(bank_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    profiles = [p for p in bank.get("profiles", []) if p.get("id") != voice_id]
    profiles.append({
        "id": voice_id,
        "name": display_name,
        "profileFile": profile_json.name,
        "sizeKB": round(profile_json.stat().st_size / 1024.0, 1),
        "secsScore": secs_score,
        "sourceFile": source_file,
        "createdAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    })
    bank["profiles"] = profiles
    bank_path.parent.mkdir(parents=True, exist_ok=True)
    bank_path.write_text(json.dumps(bank, ensure_ascii=False, indent=2), encoding="utf-8")


def clone_and_preview_in_sandbox(
    sample_audio: Path,
    out_prefix: Path,
    display_name: str | None = None,
    start_sec: float = 0.0,
    dur_sec: float = 4.8,
    preview_text: str | None = None,
    speed: float = 1.06,
    model: str = VIENEU_DEFAULT_MODEL,
    bank_path: Path | None = None,
) -> dict:
    """
    Clone an uploaded voice sample right inside Claude's sandbox, generate:
      - <out_prefix>.json          (~17 KB reusable cloned voice profile)
      - <out_prefix>_preview.mp3   (48 kHz spoken preview in cloned voice)
      - <out_prefix>_player.html   (A/B comparison HTML5 player: Original vs Cloned + SECS score)
    And register it in voice_bank.json.
    """
    bin_p, home = _find_or_bootstrap_vieneu_rust(model=model)
    env = os.environ.copy()
    env["VIENEU_HOME"] = str(home)

    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", out_prefix.name.strip().lower()).strip("_") or "my_voice"
    disp = display_name or slug.replace("_", " ").title()
    out_dir = out_prefix.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    profile_json = out_dir / f"{slug}.json"
    preview_mp3 = out_dir / f"{slug}_preview.mp3"
    player_html = out_dir / f"{slug}_player.html"
    test_text = preview_text or DEFAULT_PREVIEW_TEXT
    norm_test_text = normalize_vi_phonetics(test_text)

    with tempfile.TemporaryDirectory() as td:
        prep_wav = Path(td) / "ref_24k.wav"
        orig_mp3 = Path(td) / "orig.mp3"
        raw_prev_wav = Path(td) / "preview_raw.wav"
        clean_prev_wav = Path(td) / "preview_48k.wav"

        combined = ""
        last_err = ""
        used_start = start_sec
        offsets = (0.0, 0.25, -0.35)
        for attempt, delta in enumerate(offsets):
            req_start = max(0.0, start_sec + delta)
            print(f"==> Extracting clean {dur_sec:.1f}s reference clip (from {req_start:.2f}s) of {sample_audio.name}...")
            used_start = _extract_clean_ref_clip(sample_audio, prep_wav, start_sec=req_start, dur_sec=dur_sec)
            _wav_to_mp3(prep_wav, orig_mp3, bitrate="96k")

            cmd = [
                str(bin_p), "clone",
                "--model", model,
                "--ref", str(prep_wav),
                "--name", disp,
                "--save-voice", str(profile_json),
                "--speed", f"{speed:.2f}",
                "-t", norm_test_text,
                "-o", str(raw_prev_wav),
            ]
            print(f"==> Cloning voice '{slug}' ({disp}) & synthesizing preview via VieNeu-TTS-Rust ({model})...")
            rc, out, err, timed_out = _run_with_hard_timeout(cmd, env=env, timeout=30)
            combined = (out + "\n" + err).strip()
            if not timed_out and rc == 0 and profile_json.exists() and raw_prev_wav.exists():
                break
            if timed_out:
                last_err = f"clone timed out after 30s on attempt {attempt + 1} (start={used_start:.2f}s)"
                print(f"⚠ {last_err} — retrying with shifted start cut...")
            else:
                last_err = f"exit {rc}:\n{combined}"
            raw_prev_wav.unlink(missing_ok=True)
        else:
            raise RuntimeError(f"VieNeu clone failed after {len(offsets)} attempts: {last_err}")

        if combined:
            print(combined)

        secs_score = None
        m = re.search(r"SECS[^0-9]*([0-9]+\.[0-9]+)", combined, re.IGNORECASE)
        if m:
            secs_score = float(m.group(1))

        _ensure_wav_48k_mono(raw_prev_wav, clean_prev_wav)
        _wav_to_mp3(clean_prev_wav, preview_mp3, bitrate="128k")

        build_voice_preview_html(
            out_html=player_html,
            title=f"So sánh & Nghe thử giọng Clone: {disp}",
            subtitle=f"Nguồn mẫu: {sample_audio.name} (cắt {dur_sec:.1f}s từ {used_start:.2f}s) · Hồ sơ: {profile_json.name}",
            cloned_mp3=preview_mp3,
            preview_text=test_text,
            orig_mp3=orig_mp3,
            secs_score=secs_score,
            profile_filename=profile_json.name,
        )

    ledger = bank_path or (out_dir / "voice_bank.json")
    _update_voice_bank_ledger(ledger, slug, disp, profile_json, secs_score, sample_audio.name)

    kb = profile_json.stat().st_size / 1024.0
    q_label = ""
    if secs_score is not None:
        if secs_score >= 0.80:
            q_label = " (RẤT GIỐNG — Sẵn sàng sản xuất!)"
        elif secs_score >= 0.70:
            q_label = " (TỐT — Dùng tốt cho TikTok)"
        else:
            q_label = " (THẤP — Gợi ý thử --start sang đoạn 4.8s khác rõ/ít ồn hơn)"

    print(f"\n✓ Clone & Preview hoàn tất cho '{disp}' ({slug}):")
    print(f"  - Hồ sơ tái sử dụng : {profile_json} ({kb:.1f} KB)")
    print(f"  - Audio nghe thử    : {preview_mp3} ({preview_mp3.stat().st_size/1024:.1f} KB)")
    print(f"  - Trình so sánh A/B : {player_html} ({player_html.stat().st_size/1024:.1f} KB)")
    print(f"  - Sổ Bộ Giọng Clone : {ledger}")
    if secs_score is not None:
        print(f"  - Điểm giống SECS   : {secs_score:.3f}{q_label}")

    return {
        "id": slug,
        "name": disp,
        "profileJson": str(profile_json),
        "previewMp3": str(preview_mp3),
        "playerHtml": str(player_html),
        "voiceBankJson": str(ledger),
        "secsScore": secs_score,
    }


def clone_voice_in_sandbox(
    sample_audio: Path,
    out_profile_json: Path,
    profile_name: str = "my_voice",
    model: str = VIENEU_DEFAULT_MODEL,
) -> Path:
    res = clone_and_preview_in_sandbox(
        sample_audio=sample_audio,
        out_prefix=out_profile_json.with_suffix(""),
        display_name=profile_name,
        model=model,
    )
    return Path(res["profileJson"])


def cmd_preview_profile(
    profile_json: Path,
    out_mp3: Path,
    text: str | None = None,
    speed: float = 1.06,
    model: str = VIENEU_DEFAULT_MODEL,
) -> int:
    bin_p, home = _find_or_bootstrap_vieneu_rust(model=model)
    env = os.environ.copy()
    env["VIENEU_HOME"] = str(home)
    sample_text = text or DEFAULT_PREVIEW_TEXT
    norm_text = normalize_vi_phonetics(sample_text)

    with tempfile.TemporaryDirectory() as td:
        raw_wav = Path(td) / "raw.wav"
        clean_wav = Path(td) / "clean.wav"
        cmd = [
            str(bin_p), "speak",
            "--model", model,
            "--voice-file", str(profile_json),
            "--speed", f"{speed:.2f}",
            "--clone-candidates", "1",
            "-t", norm_text,
            "-o", str(raw_wav),
        ]
        last_err = ""
        for attempt in range(2):
            rc, out, err, timed_out = _run_with_hard_timeout(cmd, env=env, timeout=35)
            if not timed_out and rc == 0 and raw_wav.exists():
                break
            last_err = f"timeout 35s on attempt {attempt + 1}" if timed_out else f"exit {rc}: {out}\n{err}"
            raw_wav.unlink(missing_ok=True)
        else:
            print(f"✗ Preview synthesis failed:\n{last_err}")
            return 1
        _ensure_wav_48k_mono(raw_wav, clean_wav)
        _wav_to_mp3(clean_wav, out_mp3)

    out_html = out_mp3.with_name(f"{out_mp3.stem}_player.html")
    build_voice_preview_html(
        out_html=out_html,
        title=f"Nghe thử giọng Clone: {profile_json.stem}",
        subtitle=f"Hồ sơ: {profile_json.name} · Tốc độ {speed:.2f}x",
        cloned_mp3=out_mp3,
        preview_text=sample_text,
        profile_filename=profile_json.name,
    )
    print(f"✓ Cloned profile preview ready:")
    print(f"  - Audio MP3   : {out_mp3} ({out_mp3.stat().st_size/1024:.1f} KB)")
    print(f"  - HTML Player : {out_html}")
    return 0


def _is_vieneu_voice_profile(path: Path) -> tuple[bool, dict]:
    try:
        if path.stat().st_size > 2_000_000 or path.stat().st_size < 100:
            return False, {}
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return False, {}
        keys = set(data.keys())
        # VieNeu-TTS-Rust saved voice profile contains ref codes / codes / embedding fields
        if keys & {"codes", "ref_codes", "speaker_emb", "raw_ref_emb", "speaker_embedding", "embedding", "audio_codes", "tokens"}:
            return True, data
        if "ref_text" in keys and ("id" in keys or "name" in keys):
            return True, data
    except Exception:
        pass
    return False, {}


def cmd_bank_list(extra_dirs: list[Path] | None = None) -> int:
    search_dirs = [
        Path.cwd(),
        Path.cwd() / "out",
        Path("/mnt/project"),
        Path("/mnt/user-data/uploads"),
        Path.home() / ".tiktok-voice-bank" / "voices",
    ]
    if extra_dirs:
        search_dirs = extra_dirs + search_dirs

    seen: set[Path] = set()
    found: list[tuple[Path, dict]] = []
    for d in search_dirs:
        if not d.exists() or not d.is_dir():
            continue
        for jf in sorted(d.glob("*.json")):
            rp = jf.resolve()
            if rp in seen:
                continue
            seen.add(rp)
            ok, meta = _is_vieneu_voice_profile(rp)
            if ok:
                found.append((rp, meta))

    if not found:
        print("Chưa tìm thấy hồ sơ giọng clone (.json) nào trong thư mục hiện tại / Claude Project.")
        print("→ Thả 1 file âm thanh/video 4–6 giây vào khung chat và chạy: clone-preview <file> out/<ten_giong>")
        return 0

    print(f"=== Bộ Giọng Clone Đã Lưu ({len(found)} giọng sẵn sàng tái sử dụng) ===")
    for i, (p, meta) in enumerate(found, 1):
        name = meta.get("name") or meta.get("id") or p.stem
        kb = p.stat().st_size / 1024.0
        print(f"  {i:>2}. {p.name:<28} | {name:<22} | {kb:.1f} KB | {p}")
    return 0


def _synth_project_with_rust_profile(
    project: dict,
    out_audio_dir: Path,
    profile_json: Path,
    speed: float = 1.06,
    model: str = VIENEU_DEFAULT_MODEL,
) -> dict:
    bin_p, home = _find_or_bootstrap_vieneu_rust(model=model)
    env = os.environ.copy()
    env["VIENEU_HOME"] = str(home)

    prof_id = profile_json.stem
    out_audio_dir.mkdir(parents=True, exist_ok=True)
    scenes = project.get("scenes", [])
    generated = {}
    for idx, sc in enumerate(scenes, 1):
        sid = sc["id"]
        deliv = resolve_scene_delivery(sc, idx - 1, len(scenes), base_speed=speed)
        text = sculpt_scene_prosody(sc["narration"], deliv, supports_cue_tags=False)
        raw_wav = out_audio_dir / f"{sid}.raw.wav"
        final_wav = out_audio_dir / f"{sid}.wav"
        print(
            f"  [{idx}/{len(scenes)}] {sid:<20} -> cloned '{prof_id}' "
            f"(tone={deliv['tone']}, speed={deliv['speed']:.2f}x)"
        )
        last_err = ""
        for attempt in range(2):
            rc, out, err, timed_out = _run_with_hard_timeout(
                [
                    str(bin_p), "speak",
                    "--model", model,
                    "--voice-file", str(profile_json),
                    "--speed", f"{deliv['speed']:.2f}",
                    "--clone-candidates", "1",
                    "-t", text,
                    "-o", str(raw_wav),
                ],
                env=env,
                timeout=35,
            )
            if not timed_out and rc == 0 and raw_wav.exists():
                break
            last_err = f"timeout 35s on attempt {attempt + 1}" if timed_out else f"exit {rc}:\n{out}\n{err}"
            raw_wav.unlink(missing_ok=True)
        else:
            raise RuntimeError(f"VieNeu-TTS-Rust speak failed on {sid}: {last_err}")
        _ensure_wav_48k_mono(raw_wav, final_wav, tone=deliv["tone"])
        raw_wav.unlink(missing_ok=True)
        generated[sid] = str(final_wav)
    return {"mode": "per_scene", "provider": f"vieneu-rust-clone:{prof_id}", "files": generated}


def _synth_project_with_rust_preset(
    project: dict,
    out_audio_dir: Path,
    preset_id: str,
    speed: float = 1.06,
    model: str = VIENEU_DEFAULT_MODEL,
) -> dict:
    """Synthesize all scenes using one of the 33 built-in offline VieNeu-TTS-Rust 48 kHz voices (unlimited & free)."""
    out_audio_dir.mkdir(parents=True, exist_ok=True)
    scenes = project.get("scenes", [])
    generated = {}
    for idx, sc in enumerate(scenes, 1):
        sid = sc["id"]
        deliv = resolve_scene_delivery(sc, idx - 1, len(scenes), base_speed=speed)
        text = sculpt_scene_prosody(sc["narration"], deliv, supports_cue_tags=False)
        final_wav = out_audio_dir / f"{sid}.wav"
        print(
            f"  [{idx}/{len(scenes)}] {sid:<20} -> offline 48kHz '{preset_id}' "
            f"(tone={deliv['tone']}, speed={deliv['speed']:.2f}x)"
        )
        _synth_rust_preset_one(text, preset_id, final_wav, speed=deliv["speed"], tone=deliv["tone"], model=model)
        generated[sid] = str(final_wav)
    return {"mode": "per_scene", "provider": f"vieneu-rust-preset:{preset_id}", "files": generated}


def synth_project_auto(
    project_json: Path,
    out_audio_dir: Path,
    voice_id: str | None = None,
    speed: float = 1.06,
    api_key: str | None = None,
    voice_profile: Path | None = None,
    clone_from: Path | None = None,
    save_profile: Path | None = None,
) -> dict:
    project = json.loads(project_json.read_text(encoding="utf-8"))
    scenes = project.get("scenes", [])
    out_audio_dir.mkdir(parents=True, exist_ok=True)

    # 1. Cloned voice / saved profile path (VieNeu-TTS-Rust inside container)
    if clone_from is not None:
        prof_out = save_profile or (out_audio_dir.parent / "cloned_voice_profile.json")
        voice_profile = clone_voice_in_sandbox(clone_from, prof_out, profile_name=prof_out.stem)
    if voice_profile is not None:
        return _synth_project_with_rust_profile(project, out_audio_dir, voice_profile, speed=speed)

    # 2. Cloud API path (VieNeu v4 Free — NO key/account needed — OR keyed with VIENEU_API_KEY)
    api_key = api_key or os.environ.get("VIENEU_API_KEY") or None
    v_cfg = project.get("voice", {})
    chosen_voice = voice_id or v_cfg.get("cloudVoiceId") or DEFAULT_VOICE_ID
    if chosen_voice.lower() in ("auto", "default", ""):
        chosen_voice = DEFAULT_VOICE_ID

    deliveries = [resolve_scene_delivery(sc, i, len(scenes), base_speed=speed) for i, sc in enumerate(scenes)]
    sculpted_texts = [
        sculpt_scene_prosody(sc["narration"], d, supports_cue_tags=True)
        for sc, d in zip(scenes, deliveries)
    ]
    total_chars = sum(len(t) for t in sculpted_texts)

    use_single_batch = False
    if not api_key:
        try:
            st, _, body = _http_request(f"{VIENEU_API_BASE}/free", timeout=15)
        except ConnectionError as e:
            raise RuntimeError(f"{e}\n\n{EGRESS_HELP_MSG}") from e

        if st == 200:
            info = json.loads(body.decode("utf-8"))
            rem = info.get("remaining", {})
            rem_chars = int(rem.get("characters", 0))
            rem_reqs = int(rem.get("requests", 0))
            max_per_req = int(info.get("limits", {}).get("characters_per_request", 1000))
            print(f"==> VieNeu v4 Free API quota: {rem_chars} chars / {rem_reqs} reqs remaining | Script: {total_chars} chars ({len(scenes)} scenes)")
            if not info.get("available", True) or rem_chars < total_chars or rem_reqs < 1:
                rust_preset = _map_cloud_voice_to_rust_preset(chosen_voice)
                print(
                    f"⚠ VieNeu Free Cloud hết hạn mức hôm nay (còn {rem_chars} ký tự, {rem_reqs} lượt) "
                    f"→ Tự động chuyển sang giọng 48 kHz offline '{rust_preset}' (miễn phí không giới hạn)!"
                )
                return _synth_project_with_rust_preset(project, out_audio_dir, rust_preset, speed=speed)
            if rem_reqs < len(scenes) and (total_chars + len(scenes) * 2) <= max_per_req:
                use_single_batch = True
                print("==> Conserving daily request quota: synthesizing all scenes in 1 batch API call...")

    if use_single_batch:
        joined = ". ".join(t.rstrip(".!?") for t in sculpted_texts) + "."
        batch_wav = out_audio_dir / "_vieneu_batch.wav"
        ok, msg, _ = _synth_cloud_one(joined, chosen_voice, batch_wav, speed=speed, api_key=api_key, tone="clear")
        if not ok:
            if not api_key and _is_cloud_quota_error(msg):
                rust_preset = _map_cloud_voice_to_rust_preset(chosen_voice)
                print(
                    f"⚠ VieNeu Free Cloud tạm hết quỹ chung ({msg.split(':')[0]}) "
                    f"→ Tự động chuyển sang giọng 48 kHz offline '{rust_preset}' (miễn phí không giới hạn)!"
                )
                return _synth_project_with_rust_preset(project, out_audio_dir, rust_preset, speed=speed)
            raise RuntimeError(f"VieNeu batch synthesis failed: {msg}")
        return {"mode": "single_batch", "provider": f"vieneu-v4-free:{chosen_voice}", "batch_wav": str(batch_wav)}

    generated = {}
    last_rem = ""
    for idx, (sc, text, deliv) in enumerate(zip(scenes, sculpted_texts, deliveries), 1):
        sid = sc["id"]
        wav_path = out_audio_dir / f"{sid}.wav"
        ok, msg, hdrs = _synth_cloud_one(
            text, chosen_voice, wav_path, speed=deliv["speed"], api_key=api_key, tone=deliv["tone"]
        )
        if not ok:
            if not api_key and _is_cloud_quota_error(msg):
                rust_preset = _map_cloud_voice_to_rust_preset(chosen_voice)
                print(
                    f"⚠ VieNeu Free Cloud tạm hết quỹ chung ({msg.split(':')[0]}) "
                    f"→ Tự động chuyển sang giọng 48 kHz offline '{rust_preset}' cho toàn bộ video (miễn phí không giới hạn)!"
                )
                return _synth_project_with_rust_preset(project, out_audio_dir, rust_preset, speed=speed)
            raise RuntimeError(f"VieNeu synthesis failed on scene {sid}: {msg}")
        rem_c = hdrs.get("X-Free-Characters-Remaining") or hdrs.get("x-free-characters-remaining")
        rem_r = hdrs.get("X-Free-Requests-Remaining") or hdrs.get("x-free-requests-remaining")
        if rem_c is not None:
            last_rem = f" (free left: {rem_c} chars, {rem_r} reqs)"
        print(
            f"  [{idx}/{len(scenes)}] {sid:<20} -> '{chosen_voice}' "
            f"(tone={deliv['tone']}, speed={deliv['speed']:.2f}x){last_rem}"
        )
        generated[sid] = str(wav_path)

    prov = f"vieneu-v4-cloud:{chosen_voice}" if api_key else f"vieneu-v4-free:{chosen_voice}"
    return {"mode": "per_scene", "provider": prov, "files": generated}


def _pop_opt(args: list[str], flag: str, default=None):
    if flag in args:
        i = args.index(flag)
        val = args[i + 1]
        del args[i : i + 2]
        return val
    return default


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1]
    args = list(sys.argv[2:])
    api_key = _pop_opt(args, "--api-key", os.environ.get("VIENEU_API_KEY"))
    model = _pop_opt(args, "--model", VIENEU_DEFAULT_MODEL)

    if cmd == "status":
        sys.exit(cmd_status(api_key=api_key))
    elif cmd == "search":
        q = " ".join(a for a in args if not a.startswith("--"))
        sys.exit(cmd_search(query=q, api_key=api_key))
    elif cmd == "cast":
        gender = _pop_opt(args, "--gender", "")
        region = _pop_opt(args, "--region", "")
        style = _pop_opt(args, "--style", "")
        limit = int(_pop_opt(args, "--limit", "6"))
        sys.exit(cmd_cast(gender=gender, region=region, style=style, limit=limit, api_key=api_key))
    elif cmd == "bank-list":
        extra = [Path(a).expanduser().resolve() for a in args if not a.startswith("--")]
        sys.exit(cmd_bank_list(extra_dirs=extra))
    elif cmd == "preview-cloud":
        text = _pop_opt(args, "--text")
        speed = float(_pop_opt(args, "--speed", "1.06"))
        if len(args) < 2:
            print("Usage: python3 scripts/claude_voice_engine.py preview-cloud <voice_id> <out.mp3> [--text '...']")
            sys.exit(1)
        sys.exit(cmd_preview_cloud(args[0], Path(args[1]).expanduser().resolve(), text=text, speed=speed, api_key=api_key))
    elif cmd in ("clone-preview", "clone"):
        name = _pop_opt(args, "--name")
        start_s = float(_pop_opt(args, "--start", "0"))
        dur_s = float(_pop_opt(args, "--dur", "4.8"))
        text = _pop_opt(args, "--text")
        speed = float(_pop_opt(args, "--speed", "1.06"))
        bank_p = _pop_opt(args, "--bank")
        if len(args) < 2:
            print("Usage: python3 scripts/claude_voice_engine.py clone-preview <sample_audio> <out_prefix> [--name 'Tên'] [--start 0 --dur 4.8]")
            sys.exit(1)
        sample = Path(args[0]).expanduser().resolve()
        out_pref = Path(args[1]).expanduser().resolve()
        if out_pref.suffix.lower() == ".json":
            out_pref = out_pref.with_suffix("")
        clone_and_preview_in_sandbox(
            sample_audio=sample,
            out_prefix=out_pref,
            display_name=name,
            start_sec=start_s,
            dur_sec=dur_s,
            preview_text=text,
            speed=speed,
            model=model,
            bank_path=Path(bank_p).expanduser().resolve() if bank_p else None,
        )
    elif cmd == "preview-profile":
        text = _pop_opt(args, "--text")
        speed = float(_pop_opt(args, "--speed", "1.06"))
        if len(args) < 2:
            print("Usage: python3 scripts/claude_voice_engine.py preview-profile <profile.json> <out.mp3> [--text '...']")
            sys.exit(1)
        sys.exit(cmd_preview_profile(Path(args[0]).expanduser().resolve(), Path(args[1]).expanduser().resolve(), text=text, speed=speed, model=model))
    elif cmd == "synth-project":
        voice = _pop_opt(args, "--voice")
        speed = float(_pop_opt(args, "--speed", "1.06"))
        prof = _pop_opt(args, "--voice-profile")
        clone_src = _pop_opt(args, "--clone-from")
        save_prof = _pop_opt(args, "--save-profile")
        if len(args) < 2:
            print("Usage: python3 scripts/claude_voice_engine.py synth-project <project.json> <out_audio_dir> [--voice <id> | --voice-profile <file.json>]")
            sys.exit(1)
        res = synth_project_auto(
            Path(args[0]).expanduser().resolve(),
            Path(args[1]).expanduser().resolve(),
            voice_id=voice,
            speed=speed,
            api_key=api_key,
            voice_profile=Path(prof).expanduser().resolve() if prof else None,
            clone_from=Path(clone_src).expanduser().resolve() if clone_src else None,
            save_profile=Path(save_prof).expanduser().resolve() if save_prof else None,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Unknown command: {cmd}\n")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
