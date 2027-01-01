#!/usr/bin/env python3
"""
Persistent Voice Bank & Cloning Manager powered by VieNeu-TTS-Rust (48 kHz, Offline, Free).
Manages both the 33 built-in Vietnamese preset voices (North/Central/South) and
reusable cloned voice profiles saved permanently in ~/.tiktok-voice-bank/voices/.

Commands:
  python3 scripts/voice_bank.py list [--region Bac|Trung|Nam] [--gender nam|nu] [--json]
  python3 scripts/voice_bank.py suggest
  python3 scripts/voice_bank.py clone --ref <audio_or_video> --id <slug> --name "<Name>" [--start 0] [--dur 4.5] [--no-denoise]
  python3 scripts/voice_bank.py preview --voice <id_or_preset> [--text "..."] [--speed 1.12] [--out /tmp/preview.wav]
  python3 scripts/voice_bank.py delete --id <slug>
  python3 scripts/voice_bank.py export --id <slug> --out <slug>_voice.zip
  python3 scripts/voice_bank.py import <slug>_voice.zip
"""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile

VOICE_BANK_HOME = Path(os.environ.get("VIENEU_HOME", Path.home() / ".tiktok-voice-bank"))
VIENEU_BIN = VOICE_BANK_HOME / "bin" / "vieneu"
VOICES_DIR = VOICE_BANK_HOME / "voices"
REGISTRY_PATH = VOICES_DIR / "registry.json"
DEFAULT_MODEL = os.environ.get("VIENEU_MODEL", "q8")


def ensure_vieneu():
    if not VIENEU_BIN.exists():
        raise FileNotFoundError(
            f"VieNeu binary not found at {VIENEU_BIN}. Run: bash scripts/setup_vieneu.sh"
        )


def vieneu_env() -> dict:
    env = os.environ.copy()
    env["VIENEU_HOME"] = str(VOICE_BANK_HOME)
    env["VIENEU_MODEL"] = DEFAULT_MODEL
    return env


def load_registry() -> dict:
    if not REGISTRY_PATH.exists():
        return {"version": 1, "profiles": []}
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def save_registry(reg: dict):
    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    REGISTRY_PATH.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")


def get_vieneu_voices(region: str | None = None, gender: str | None = None) -> list[dict]:
    ensure_vieneu()
    cmd = [str(VIENEU_BIN), "voices", "--json"]
    if region:
        cmd.extend(["--region", region])
    if gender:
        cmd.extend(["--gender", gender])
    out = subprocess.check_output(cmd, env=vieneu_env(), text=True)
    data = json.loads(out)
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return data.get("presets", data.get("voices", []))
    return []


def extract_clean_ref_clip(src: Path, out_wav: Path, start_sec: float = 0.0, dur_sec: float = 4.8):
    """Extract a clean 48kHz mono WAV slice (3.5-5s optimal for VieNeu zero-shot cloning)."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-ss",
        f"{start_sec:.2f}",
        "-t",
        f"{dur_sec:.2f}",
        "-i",
        str(src),
        "-vn",
        "-ar",
        "48000",
        "-ac",
        "1",
        str(out_wav),
    ]
    subprocess.run(cmd, check=True)


def cmd_list(region: str | None, gender: str | None, as_json: bool):
    reg = load_registry()
    presets = get_vieneu_voices(region=region, gender=gender)
    if as_json:
        print(json.dumps({"clonedProfiles": reg.get("profiles", []), "vieneuVoices": presets}, ensure_ascii=False, indent=2))
        return

    profiles = reg.get("profiles", [])
    print(f"=== KHO GIỌNG CLONE ĐÃ LƯU ({len(profiles)}) — {VOICES_DIR} ===")
    if not profiles:
        print("  (Chưa có giọng clone nào. Dùng: python3 scripts/voice_bank.py clone --ref <file> --id <id> --name \"<Tên>\")")
    for p in profiles:
        secs = p.get("secsScore")
        secs_str = f"SECS {secs:.2f}" if isinstance(secs, (int, float)) else "SECS n/a"
        print(f"  • {p['id']:<20} | {p['name']} ({secs_str}) — model: {p.get('model','q8')}")

    print(f"\n=== GIỌNG VIENEU 48 kHz CÓ SẴN ({len(presets)}) ===")
    for v in presets:
        vid = v.get("id") or v.get("slug") or v.get("name", "")
        name = v.get("name") or vid
        reg_str = v.get("region") or "-"
        gen_str = v.get("gender") or "-"
        is_clone = " [CLONED]" if v.get("cloned") or v.get("custom") else ""
        print(f"  • {vid:<22} | {name:<22} | {reg_str:<8} | {gen_str}{is_clone}")


def cmd_suggest():
    reg = load_registry()
    presets = get_vieneu_voices()
    print("=== GỢI Ý CHỌN NHANH GIỌNG ĐỌC OFFLINE 48 kHz (VIENEU-TTS-RUST) ===")
    if reg.get("profiles"):
        print("\n[A] Giọng ĐÃ CLONE & LƯU SẴN trong Kho Giọng của bạn:")
        for p in reg["profiles"]:
            secs = p.get("secsScore")
            q = f"SECS {secs:.2f}" if isinstance(secs, (int, float)) else ""
            print(f"  - id: {p['id']} | {p['name']} {q}")
    print("\n[B] Giọng AI 3 miền dựng sẵn (chạy Offline, miễn phí 100%):")
    buckets = {}
    for v in presets:
        if v.get("cloned") or v.get("custom"):
            continue
        key = f"{v.get('region', 'Khac')} / {v.get('gender', 'Khac')}"
        buckets.setdefault(key, []).append(v)
    for k, items in buckets.items():
        sample = ", ".join(f"{x.get('id') or x.get('slug')} ({x.get('name')})" for x in items[:3])
        print(f"  - {k:<18}: {sample}")


def cmd_clone(
    ref_path: Path,
    voice_id: str,
    display_name: str,
    start_sec: float = 0.0,
    dur_sec: float = 4.8,
    no_denoise: bool = False,
    model: str = DEFAULT_MODEL,
):
    ensure_vieneu()
    if not ref_path.exists():
        raise FileNotFoundError(f"Reference audio/video not found: {ref_path}")

    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", voice_id.strip().lower()).strip("_")
    if not slug:
        raise ValueError("Invalid voice --id")

    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    ref_wav = VOICES_DIR / f"{slug}_ref.wav"
    preview_wav = VOICES_DIR / f"{slug}_preview.wav"

    print(f"==> Extracting clean {dur_sec}s reference clip from {ref_path.name}...")
    extract_clean_ref_clip(ref_path, ref_wav, start_sec=start_sec, dur_sec=dur_sec)

    test_text = (
        "Xin chào mọi người, đây là bản nghe thử giọng đọc đã được lưu vào kho giọng của bạn. "
        "Từ bây giờ bạn có thể dùng lại giọng này cho mọi video TikTok hoàn toàn miễn phí."
    )
    cmd = [
        str(VIENEU_BIN),
        "clone",
        "--model",
        model,
        "--ref",
        str(ref_wav),
        "--id",
        slug,
        "--name",
        display_name,
        "--speed",
        "1.08",
        "-t",
        test_text,
        "-o",
        str(preview_wav),
    ]
    if no_denoise:
        cmd.append("--no-denoise")

    print(f"==> Enrolling & cloning voice profile '{slug}' ({display_name})...")
    proc = subprocess.run(cmd, env=vieneu_env(), capture_output=True, text=True)
    combined_out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    if proc.returncode != 0:
        print(combined_out)
        raise RuntimeError(f"vieneu clone failed with exit code {proc.returncode}")

    print(combined_out.strip())

    # Parse SECS similarity score if reported
    secs_score = None
    m = re.search(r"SECS[^0-9]*([0-9]+\.[0-9]+)", combined_out, re.IGNORECASE)
    if m:
        secs_score = float(m.group(1))

    profile_json = VOICES_DIR / f"{slug}.json"
    reg = load_registry()
    profiles = [p for p in reg.get("profiles", []) if p.get("id") != slug]
    entry = {
        "id": slug,
        "name": display_name,
        "engine": "vieneu-rust",
        "model": model,
        "profileJson": str(profile_json),
        "refWav": str(ref_wav),
        "previewWav": str(preview_wav),
        "secsScore": secs_score,
        "sourceFile": ref_path.name,
        "createdAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    profiles.append(entry)
    reg["profiles"] = profiles
    save_registry(reg)

    quality_hint = ""
    if secs_score is not None:
        if secs_score >= 0.80:
            quality_hint = " (RẤT GIỐNG — Sẵn sàng dùng sản xuất!)"
        elif secs_score >= 0.70:
            quality_hint = " (TỐT — Dùng tốt cho video TikTok)"
        else:
            quality_hint = " (THẤP — Nên thử cắt đoạn mẫu 4s khác ít vang/nhiễu hơn)"

    print(f"\n✓ Saved reusable voice profile '{slug}' -> {profile_json}")
    print(f"  Preview audio : {preview_wav}")
    if secs_score is not None:
        print(f"  SECS Score    : {secs_score:.3f}{quality_hint}")
    print(f"  Reuse command : bash scripts/produce.sh projects/<slug>.json out/<slug>.mp4 --voice-profile {slug}")


def cmd_preview(voice_id: str, text: str, speed: float, out_path: Path, model: str = DEFAULT_MODEL):
    ensure_vieneu()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(VIENEU_BIN),
        "speak",
        "--model",
        model,
        "-v",
        voice_id,
        "--speed",
        f"{speed:.2f}",
        "--clone-candidates",
        "1",
        "-t",
        text,
        "-o",
        str(out_path),
    ]
    subprocess.run(cmd, env=vieneu_env(), check=True)
    print(f"✓ Generated preview ({voice_id}) -> {out_path}")


def cmd_delete(voice_id: str):
    ensure_vieneu()
    subprocess.run([str(VIENEU_BIN), "voices", "--delete", voice_id], env=vieneu_env(), check=False)
    for f in [VOICES_DIR / f"{voice_id}.json", VOICES_DIR / f"{voice_id}_ref.wav", VOICES_DIR / f"{voice_id}_preview.wav"]:
        f.unlink(missing_ok=True)
    reg = load_registry()
    reg["profiles"] = [p for p in reg.get("profiles", []) if p.get("id") != voice_id]
    save_registry(reg)
    print(f"✓ Deleted voice profile '{voice_id}'.")


def cmd_export(voice_id: str, out_zip: Path):
    profile_json = VOICES_DIR / f"{voice_id}.json"
    if not profile_json.exists():
        raise FileNotFoundError(f"Profile JSON not found: {profile_json}")
    reg = load_registry()
    meta = next((p for p in reg.get("profiles", []) if p.get("id") == voice_id), {"id": voice_id, "name": voice_id})
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(profile_json, f"{voice_id}.json")
        zf.writestr("meta.json", json.dumps(meta, ensure_ascii=False, indent=2))
        ref_wav = VOICES_DIR / f"{voice_id}_ref.wav"
        if ref_wav.exists():
            zf.write(ref_wav, f"{voice_id}_ref.wav")
    print(f"✓ Exported portable voice profile -> {out_zip} ({out_zip.stat().st_size / 1024:.1f} KB)")


def cmd_import(zip_path: Path):
    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        meta = json.loads(zf.read("meta.json").decode("utf-8"))
        vid = meta["id"]
        for name in zf.namelist():
            if name == "meta.json":
                continue
            target = VOICES_DIR / Path(name).name
            target.write_bytes(zf.read(name))
    meta["profileJson"] = str(VOICES_DIR / f"{vid}.json")
    meta["refWav"] = str(VOICES_DIR / f"{vid}_ref.wav")
    reg = load_registry()
    reg["profiles"] = [p for p in reg.get("profiles", []) if p.get("id") != vid] + [meta]
    save_registry(reg)
    print(f"✓ Imported voice profile '{vid}' ({meta.get('name', vid)}) into {VOICES_DIR}")


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)
    cmd = args[0]

    def get_opt(flag: str, default=None):
        if flag in args:
            idx = args.index(flag)
            if idx + 1 < len(args):
                return args[idx + 1]
        return default

    if cmd == "list":
        cmd_list(get_opt("--region"), get_opt("--gender"), "--json" in args)
    elif cmd == "suggest":
        cmd_suggest()
    elif cmd == "clone":
        ref = get_opt("--ref")
        vid = get_opt("--id")
        name = get_opt("--name") or vid
        if not ref or not vid:
            print("Usage: python3 scripts/voice_bank.py clone --ref <file> --id <slug> --name \"<Name>\"")
            sys.exit(1)
        cmd_clone(
            Path(ref).expanduser().resolve(),
            vid,
            name,
            start_sec=float(get_opt("--start", "0")),
            dur_sec=float(get_opt("--dur", "4.8")),
            no_denoise="--no-denoise" in args,
            model=get_opt("--model", DEFAULT_MODEL),
        )
    elif cmd == "preview":
        vid = get_opt("--voice")
        if not vid:
            print("Usage: python3 scripts/voice_bank.py preview --voice <id> [--text \"...\"] [--out /tmp/preview.wav]")
            sys.exit(1)
        txt = get_opt(
            "--text",
            "Nếu như chỉ có điện thoại để giao dịch vàng, bạn vẫn cài được chỉ báo này miễn phí trên TradingView nhé.",
        )
        cmd_preview(
            vid,
            txt,
            speed=float(get_opt("--speed", "1.10")),
            out_path=Path(get_opt("--out", f"/tmp/preview_{vid}.wav")),
            model=get_opt("--model", DEFAULT_MODEL),
        )
    elif cmd == "delete":
        vid = get_opt("--id")
        if not vid:
            sys.exit(1)
        cmd_delete(vid)
    elif cmd == "export":
        cmd_export(get_opt("--id"), Path(get_opt("--out")).expanduser().resolve())
    elif cmd == "import":
        cmd_import(Path(args[1]).expanduser().resolve())
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
