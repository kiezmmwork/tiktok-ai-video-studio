#!/usr/bin/env python3
"""
Claude.ai Chat Auto-Voice Engine (100% Python stdlib — ZERO external website visits needed!):
Lets Claude directly search 700+ Vietnamese 48 kHz AI voices, synthesize per-scene audio,
and clone/reuse voices right inside Claude.ai Chat without the user ever leaving Claude!

Modes:
  1. VieNeu v4 Free Cloud API (DEFAULT — 700+ voices, 48 kHz WAV, NO API key / NO account):
       GET  https://api.vieneu.io/api/v1/free
       GET  https://api.vieneu.io/api/v1/free/voices?q=...
       POST https://api.vieneu.io/api/v1/free/audio/speech
     (Smart batch fallback: if daily request count is low and script <= 980 chars, uses 1 request!)
  2. VieNeu v4 Authenticated Cloud API (when VIENEU_API_KEY / --api-key is set):
       GET  https://api.vieneu.io/api/v1/voices          (lists 700+ voices + saved clone_... voices)
       POST https://api.vieneu.io/api/v1/audio/speech    (synthesizes preset or clone_... voice)
  3. Direct In-Chat Zero-Shot Voice Cloning (VieNeu-TTS-Rust v0.2.8 inside container):
       Clones an uploaded 4-6s audio sample directly inside Claude's sandbox into a tiny ~17 KB
       reusable JSON profile (which user saves once into Claude Project Knowledge and reuses forever!).

Usage:
  python3 scripts/claude_voice_engine.py status
  python3 scripts/claude_voice_engine.py search "nu mien bac"
  python3 scripts/claude_voice_engine.py synth-project projects/ut-bot-demo.json out/.work/scene_audio --voice ban-mai
  python3 scripts/claude_voice_engine.py clone sample.m4a out/my_voice.json --name my_voice
"""
import json
import os
import platform
import re
import shutil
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
DEFAULT_VOICE_ID = "ban-mai"
DEFAULT_USER_AGENT = "TikTokAIVideoStudio-ClaudeChat/1.0"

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
KHÔNG KẾT NỐI ĐƯỢC TỚI api.vieneu.io (Claude.ai đang bật chặn mạng mặc định)
====================================================================
Để Claude TỰ TẠO GIỌNG NÓI trực tiếp ngay trong khung chat (không cần bạn
mở web ngoài), chỉ cần bật 1 công tắc DUY NHẤT 1 lần trong Claude.ai (15 giây):
  1. Vào Claude.ai → Settings → Capabilities → Code execution and file creation
  2. Bật ON: "Allow network egress"
  3. Chọn "All domains" (hoặc thêm domain: api.vieneu.io — và github.com,
     huggingface.co nếu muốn Claude tự clone giọng ngay trong chat)
  4. Mở đoạn chat mới và chạy lại!
====================================================================
""".strip()


def normalize_vi_phonetics(text: str) -> str:
    out = text
    for term in sorted(VI_TTS_PHONETICS.keys(), key=len, reverse=True):
        pattern = re.compile(rf"(?<!\w){re.escape(term)}(?!\w)", re.IGNORECASE)
        out = pattern.sub(VI_TTS_PHONETICS[term], out)
    out = re.sub(r"\s+", " ", out).strip()
    return out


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
        body = e.read()
        return e.code, dict(e.headers.items()), body
    except urllib.error.URLError as e:
        raise ConnectionError(f"Network unreachable ({url}): {e.reason}") from e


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
        print("  - API key         : ĐÃ CẤP (sẽ dùng /api/v1/audio/speech không giới hạn free + hỗ trợ giọng clone_...)")
    return 0


def cmd_search(query: str = "", limit: int = 8, api_key: str | None = None) -> int:
    try:
        if api_key:
            # Fetch full catalog + user's cloned voices
            status, _, body = _http_request(f"{VIENEU_API_BASE}/voices?engine=v4", api_key=api_key, timeout=20)
            if status == 200:
                payload = json.loads(body.decode("utf-8"))
                all_v = payload.get("voices", payload if isinstance(payload, list) else [])
                cloned = [v for v in all_v if str(v.get("id", "")).startswith("clone_")]
                if cloned:
                    print(f"=== Giọng Đã Clone Của Bạn ({len(cloned)}) ===")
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
        vid = v.get("id", "")
        name = v.get("name", vid)
        desc = v.get("description", "")
        print(f"  {i:>2}. {vid:<22} | {name:<18} | {desc}")
    return 0


def _ensure_wav_48k_mono(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(src),
            "-af", "highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
            str(dst),
        ],
        check=True,
    )


def _synth_cloud_one(
    text: str,
    voice_id: str,
    out_wav: Path,
    speed: float = 1.06,
    api_key: str | None = None,
) -> tuple[bool, str, dict]:
    """Call VieNeu Cloud API (free or keyed) and write mastered 48kHz WAV."""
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
    _ensure_wav_48k_mono(raw_tmp, out_wav)
    raw_tmp.unlink(missing_ok=True)
    return True, "ok", headers


def _find_or_bootstrap_vieneu_rust(model: str = "q4") -> tuple[Path, Path]:
    """Locate existing VieNeu-TTS-Rust binary or auto-bootstrap into /tmp/vieneu_sandbox_cache."""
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
            # Ensure model + clone encoder are present
            models_dir = home / "models"
            has_model = any(models_dir.glob("*.gguf")) if models_dir.exists() else False
            has_enc = any("encoder" in p.name.lower() for p in models_dir.glob("*.onnx")) if models_dir.exists() else False
            if has_model and has_enc:
                return bin_p, home

    # Auto-bootstrap inside /tmp/vieneu_sandbox_cache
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

    env = os.environ.copy()
    env["VIENEU_HOME"] = str(home)
    print(f"==> Downloading VieNeu offline model '{model}' + voice cloning encoder (cached for session)...")
    subprocess.run([str(bin_p), "download", "--model", model, "--with-clone"], env=env, check=True)
    return bin_p, home


def clone_voice_in_sandbox(
    sample_audio: Path,
    out_profile_json: Path,
    profile_name: str = "my_voice",
    ref_text: str | None = None,
    model: str = "q4",
) -> Path:
    """Clone an uploaded 3.5-6s voice sample directly inside Claude's sandbox into a ~17 KB JSON."""
    bin_p, home = _find_or_bootstrap_vieneu_rust(model=model)
    env = os.environ.copy()
    env["VIENEU_HOME"] = str(home)

    clean_id = re.sub(r"[^a-zA-Z0-9_-]", "_", profile_name).strip("_") or "my_voice"
    with tempfile.TemporaryDirectory() as td:
        prep_wav = Path(td) / "ref_24k.wav"
        # Trim leading/trailing silence, cap at 5.0s clean speech, 24 kHz mono
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(sample_audio),
                "-af", "highpass=f=80,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.1,loudnorm=I=-16:TP=-1.5:LRA=11",
                "-t", "5.0", "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le",
                str(prep_wav),
            ],
            check=True,
        )
        # Note: VieNeu-TTS-Rust saves cloned voice into $VIENEU_HOME/voices/<id>.json
        cmd = [str(bin_p), "clone", str(prep_wav), "--name", clean_id]
        if ref_text:
            cmd.extend(["--text", ref_text])
        print(f"==> Cloning voice '{clean_id}' directly inside sandbox via VieNeu-TTS-Rust...")
        res = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"VieNeu clone failed:\n{res.stdout}\n{res.stderr}")
        if res.stdout.strip():
            print(res.stdout.strip())

        saved_src = home / "voices" / f"{clean_id}.json"
        if not saved_src.exists():
            # Fallback: find most recently modified json in voices/
            jfiles = sorted((home / "voices").glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
            if not jfiles:
                raise RuntimeError(f"Cloned voice profile not found in {home / 'voices'}")
            saved_src = jfiles[0]

        out_profile_json.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(saved_src, out_profile_json)
        kb = out_profile_json.stat().st_size / 1024.0
        print(f"✓ Saved reusable cloned voice profile -> {out_profile_json} ({kb:.1f} KB)")
        print("  (Lưu file .json nhỏ này vào Claude Project Knowledge để tái sử dụng cho mọi video sau!)")
        return out_profile_json


def _synth_project_with_rust_profile(
    project: dict,
    out_audio_dir: Path,
    profile_json: Path,
    model: str = "q4",
) -> dict:
    bin_p, home = _find_or_bootstrap_vieneu_rust(model=model)
    env = os.environ.copy()
    env["VIENEU_HOME"] = str(home)

    # Register profile into $VIENEU_HOME/voices/
    prof_id = re.sub(r"[^a-zA-Z0-9_-]", "_", profile_json.stem).strip("_") or "cloned_voice"
    dst_prof = home / "voices" / f"{prof_id}.json"
    dst_prof.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(profile_json, dst_prof)

    out_audio_dir.mkdir(parents=True, exist_ok=True)
    scenes = project.get("scenes", [])
    generated = {}
    for idx, sc in enumerate(scenes, 1):
        sid = sc["id"]
        text = normalize_vi_phonetics(sc["narration"])
        raw_wav = out_audio_dir / f"{sid}.raw.wav"
        final_wav = out_audio_dir / f"{sid}.wav"
        print(f"  [{idx}/{len(scenes)}] Synthesizing {sid} with cloned profile '{prof_id}'...")
        res = subprocess.run(
            [str(bin_p), "synth", text, "--voice", prof_id, "--model", model, "-o", str(raw_wav)],
            env=env,
            capture_output=True,
            text=True,
        )
        if res.returncode != 0 or not raw_wav.exists():
            raise RuntimeError(f"VieNeu-TTS-Rust synth failed on {sid}:\n{res.stdout}\n{res.stderr}")
        _ensure_wav_48k_mono(raw_wav, final_wav)
        raw_wav.unlink(missing_ok=True)
        generated[sid] = str(final_wav)
    return {"mode": "per_scene", "provider": f"vieneu-rust-clone:{prof_id}", "files": generated}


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
    """
    Synthesize all scenes of project_json directly inside Claude.ai Chat!
    Returns dict:
      - {"mode": "per_scene", "provider": ..., "files": {sid: wav_path}}
      - OR {"mode": "single_batch", "provider": ..., "batch_wav": wav_path}
    """
    project = json.loads(project_json.read_text(encoding="utf-8"))
    scenes = project.get("scenes", [])
    out_audio_dir.mkdir(parents=True, exist_ok=True)

    # 1. Voice cloning / saved profile path (VieNeu-TTS-Rust inside container)
    if clone_from is not None:
        prof_out = save_profile or (out_audio_dir.parent / "cloned_voice_profile.json")
        voice_profile = clone_voice_in_sandbox(clone_from, prof_out, profile_name=prof_out.stem)
    if voice_profile is not None:
        return _synth_project_with_rust_profile(project, out_audio_dir, voice_profile)

    # 2. Cloud API path (VieNeu v4 Free — NO key/account needed — OR keyed with VIENEU_API_KEY)
    api_key = api_key or os.environ.get("VIENEU_API_KEY") or None
    v_cfg = project.get("voice", {})
    chosen_voice = voice_id or v_cfg.get("cloudVoiceId") or DEFAULT_VOICE_ID
    if chosen_voice.lower() in ("auto", "default", ""):
        chosen_voice = DEFAULT_VOICE_ID

    norm_texts = [normalize_vi_phonetics(sc["narration"]) for sc in scenes]
    total_chars = sum(len(t) for t in norm_texts)

    # Check free quota if no API key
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
                raise RuntimeError(
                    f"VieNeu Free API đã hết hạn mức hôm nay (còn {rem_chars} ký tự, {rem_reqs} lượt; reset lúc {info.get('reset_at', '00:00 UTC+7')}). "
                    f"Bạn có thể truyền --api-key <vn_sk_...> hoặc --voice <file_ghi_am> hoặc --no-voice."
                )
            # Smart conservation: if remaining requests < len(scenes), pack into 1 single call!
            if rem_reqs < len(scenes) and (total_chars + len(scenes) * 2) <= max_per_req:
                use_single_batch = True
                print("==> Conserving daily request quota: synthesizing all scenes in 1 batch API call...")

    if use_single_batch:
        joined = ". ".join(t.rstrip(".!?") for t in norm_texts) + "."
        batch_wav = out_audio_dir / "_vieneu_batch.wav"
        ok, msg, _ = _synth_cloud_one(joined, chosen_voice, batch_wav, speed=speed, api_key=api_key)
        if not ok:
            raise RuntimeError(f"VieNeu batch synthesis failed: {msg}")
        return {"mode": "single_batch", "provider": f"vieneu-v4-free:{chosen_voice}", "batch_wav": str(batch_wav)}

    generated = {}
    last_rem = ""
    for idx, (sc, text) in enumerate(zip(scenes, norm_texts), 1):
        sid = sc["id"]
        wav_path = out_audio_dir / f"{sid}.wav"
        ok, msg, hdrs = _synth_cloud_one(text, chosen_voice, wav_path, speed=speed, api_key=api_key)
        if not ok:
            raise RuntimeError(f"VieNeu synthesis failed on scene {sid}: {msg}")
        rem_c = hdrs.get("X-Free-Characters-Remaining") or hdrs.get("x-free-characters-remaining")
        rem_r = hdrs.get("X-Free-Requests-Remaining") or hdrs.get("x-free-requests-remaining")
        if rem_c is not None:
            last_rem = f" (free left: {rem_c} chars, {rem_r} reqs)"
        print(f"  [{idx}/{len(scenes)}] {sid:<20} -> 48kHz WAV via VieNeu v4 '{chosen_voice}'{last_rem}")
        generated[sid] = str(wav_path)

    prov = f"vieneu-v4-cloud:{chosen_voice}" if api_key else f"vieneu-v4-free:{chosen_voice}"
    return {"mode": "per_scene", "provider": prov, "files": generated}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1]
    args = sys.argv[2:]
    api_key = os.environ.get("VIENEU_API_KEY")
    if "--api-key" in args:
        idx = args.index("--api-key")
        api_key = args[idx + 1]
        args = args[:idx] + args[idx + 2:]

    if cmd == "status":
        sys.exit(cmd_status(api_key=api_key))
    elif cmd == "search":
        q = " ".join(a for a in args if not a.startswith("--"))
        sys.exit(cmd_search(query=q, api_key=api_key))
    elif cmd == "clone":
        if len(args) < 2:
            print("Usage: python3 scripts/claude_voice_engine.py clone <sample_audio> <out_profile.json> [--name <id>]")
            sys.exit(1)
        sample = Path(args[0]).expanduser().resolve()
        out_j = Path(args[1]).expanduser().resolve()
        name = out_j.stem
        if "--name" in args:
            name = args[args.index("--name") + 1]
        clone_voice_in_sandbox(sample, out_j, profile_name=name)
    elif cmd == "synth-project":
        if len(args) < 2:
            print("Usage: python3 scripts/claude_voice_engine.py synth-project <project.json> <out_audio_dir> [--voice <id>]")
            sys.exit(1)
        proj = Path(args[0]).expanduser().resolve()
        out_dir = Path(args[1]).expanduser().resolve()
        voice = args[args.index("--voice") + 1] if "--voice" in args else None
        speed = float(args[args.index("--speed") + 1]) if "--speed" in args else 1.06
        prof = Path(args[args.index("--voice-profile") + 1]).expanduser().resolve() if "--voice-profile" in args else None
        clone_src = Path(args[args.index("--clone-from") + 1]).expanduser().resolve() if "--clone-from" in args else None
        save_prof = Path(args[args.index("--save-profile") + 1]).expanduser().resolve() if "--save-profile" in args else None
        res = synth_project_auto(
            proj, out_dir, voice_id=voice, speed=speed, api_key=api_key,
            voice_profile=prof, clone_from=clone_src, save_profile=save_prof,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Unknown command: {cmd}\n")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
