#!/usr/bin/env python3
"""
Zero-Internet Offline Voice Aligner for Claude.ai Web/Mobile Sandbox.
Uses ONLY Python stdlib + FFmpeg (zero external pip installs, zero model downloads):
  - Mode 1 (Single uploaded voice file): Studio-masters audio with FFmpeg, detects
    real inter-sentence pauses via silencedetect, snaps scene cuts cleanly to natural
    pauses matching syllable proportions, and generates synced Vietnamese subtitles.
  - Mode 2 (Per-scene uploaded files): Uses scene.customAudioFile directly.
  - Mode 3 (Draft visual preview --no-voice): Computes exact timing (~4.2 words/s)
    so user can preview visuals + SFX + BGM before uploading voice.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

PROTECTED_VI_PHRASES = [
    "điện thoại", "chỉ báo", "tác giả", "tài khoản", "biểu đồ",
    "giao dịch", "miễn phí", "tìm kiếm", "bố cục", "thông số",
    "vào lệnh", "trùng tên", "mặc định", "màn hình", "bước đầu tiên",
    "tiếp theo", "video sau", "lần sau", "đăng nhập", "góc trên",
    "mọi người", "hướng dẫn", "chỉnh sửa", "cài lại", "từ đầu",
]


def probe_duration_ms(path: Path) -> int:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        text=True,
    ).strip()
    return int(round(float(out) * 1000))


def split_into_subtitle_chunks(
    text: str, highlight_words: list[str] | None = None, max_words: int = 6
) -> list[str]:
    protected = list(PROTECTED_VI_PHRASES) + list(highlight_words or [])
    protected = sorted({p.strip() for p in protected if " " in p.strip()}, key=len, reverse=True)
    clauses = [c.strip() for c in re.split(r"(?<=[.,!?;:])\s+", text.strip()) if c.strip()]
    chunks: list[str] = []

    for clause in clauses:
        clean = re.sub(r"[.,;:]+$", "", clause).strip()
        if not clean:
            continue
        glued = clean
        for p in protected:
            glued = re.sub(
                re.escape(p),
                lambda m: m.group(0).replace(" ", "\u00A0"),
                glued,
                flags=re.IGNORECASE,
            )
        tokens = glued.split(" ")
        counts = [t.count("\u00A0") + 1 for t in tokens]
        total_w = sum(counts)
        if total_w <= max_words:
            chunks.append(clean)
            continue
        parts = (total_w + max_words - 1) // max_words
        target_w = total_w / parts
        cur, cur_w = [], 0
        for tok, w in zip(tokens, counts):
            if cur and (cur_w + w > max_words or (cur_w >= target_w - 0.5 and cur_w + w > target_w + 0.8)):
                chunks.append(" ".join(cur).replace("\u00A0", " "))
                cur, cur_w = [tok], w
            else:
                cur.append(tok)
                cur_w += w
        if cur:
            chunks.append(" ".join(cur).replace("\u00A0", " "))
    return chunks


def clean_display_text(text: str) -> str:
    """Strip inline markdown emphasis (**...**) and voice cue tags ([hắng giọng]) before subtitle display."""
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    s = re.sub(r"\[[^\]]{1,24}\]\s*", "", s)
    return re.sub(r"\s+", " ", s).strip()


def build_subtitles(
    narration: str,
    total_dur_ms: int,
    highlight_words: list[str],
    pad_tail_ms: int = 130,
    pad_lead_ms: int = 0,
) -> list[dict]:
    clean_narration = clean_display_text(narration)
    chunks = split_into_subtitle_chunks(clean_narration, highlight_words=highlight_words, max_words=6)
    effective_ms = max(400, total_dur_ms - pad_lead_ms - pad_tail_ms)
    weights = [max(4.0, len(re.sub(r"\s+", "", c)) + c.count(" ") * 1.2) for c in chunks]
    total_w = sum(weights) or 1.0
    cursor = float(pad_lead_ms)
    end_cap = pad_lead_ms + effective_ms
    out = []
    for i, (chunk, w) in enumerate(zip(chunks, weights)):
        s_ms = int(round(cursor))
        cursor += (w / total_w) * effective_ms
        e_ms = end_cap if i == len(chunks) - 1 else int(round(cursor))
        out.append({
            "text": chunk,
            "startMs": s_ms,
            "endMs": max(s_ms + 180, e_ms),
            "highlightWords": highlight_words,
        })
    return out


def master_audio(src: Path, out_wav: Path, enhance: bool = True):
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    af = (
        "highpass=f=85,lowpass=f=12500,afftdn=nf=-25,"
        "acompressor=threshold=-18dB:ratio=3:attack=10:release=120:makeup=2,"
        "loudnorm=I=-16:TP=-1.5:LRA=11"
        if enhance
        else "loudnorm=I=-16:TP=-1.5:LRA=11"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vn", "-af", af, "-ar", "44100", "-ac", "2", str(out_wav)],
        check=True,
    )


def detect_silence_midpoints_ms(wav_path: Path) -> list[tuple[int, int]]:
    """Return list of (midpoint_ms, gap_duration_ms) detected by FFmpeg silencedetect."""
    proc = subprocess.run(
        ["ffmpeg", "-i", str(wav_path), "-af", "silencedetect=noise=-34dB:d=0.14", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    log = proc.stderr or ""
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", log)]
    ends_durs = [
        (float(e), float(d))
        for e, d in re.findall(r"silence_end:\s*([0-9.]+)\s*\|\s*silence_duration:\s*([0-9.]+)", log)
    ]
    gaps = []
    for idx, (e, d) in enumerate(ends_durs):
        s = starts[idx] if idx < len(starts) else max(0.0, e - d)
        mid_ms = int(round(((s + e) / 2.0) * 1000))
        gaps.append((mid_ms, int(round(d * 1000))))
    return gaps


def compute_scene_cuts_ms(
    narrations: list[str], total_dur_ms: int, silence_gaps: list[tuple[int, int]]
) -> list[tuple[int, int]]:
    """Snap cumulative syllable targets to nearest real silence midpoints."""
    n = len(narrations)
    if n <= 1:
        return [(0, total_dur_ms)]

    # Weight each scene by word count + minor punctuation pause bonus
    weights = []
    for narr in narrations:
        wc = max(1, len(narr.split()))
        punct = narr.count(".") + narr.count(",") * 0.5 + narr.count("!") + narr.count("?")
        weights.append(wc + punct * 1.4)
    total_w = sum(weights)

    cuts = [0]
    acc = 0.0
    for i in range(n - 1):
        acc += weights[i]
        target_ms = int(round((acc / total_w) * total_dur_ms))
        min_allowed = cuts[-1] + 550
        max_allowed = total_dur_ms - (n - 1 - i) * 550
        window = max(1200, int(total_dur_ms * 0.08))

        best_ms = max(min_allowed, min(max_allowed, target_ms))
        best_score = -1e9
        for mid_ms, gap_dur in silence_gaps:
            if mid_ms < min_allowed or mid_ms > max_allowed:
                continue
            dist = abs(mid_ms - target_ms)
            if dist > window:
                continue
            # Prefer close to target AND longer real pause
            score = -(dist / 1000.0) + min(0.45, gap_dur / 1200.0)
            if score > best_score:
                best_score = score
                best_ms = mid_ms
        cuts.append(best_ms)
    cuts.append(total_dur_ms)
    return [(cuts[i], cuts[i + 1]) for i in range(n)]


def slice_wav(src_wav: Path, out_wav: Path, start_ms: int, end_ms: int, pad_tail_ms: int = 120):
    start_s = max(0.0, start_ms / 1000.0)
    dur_s = max(0.3, (end_ms - start_ms) / 1000.0)
    pad_s = pad_tail_ms / 1000.0
    af = (
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB,"
        "areverse,"
        f"apad=pad_dur={pad_s:.3f}"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", f"{start_s:.3f}", "-t", f"{dur_s:.3f}",
            "-i", str(src_wav), "-af", af, "-ar", "44100", "-ac", "2", str(out_wav),
        ],
        check=True,
    )


def clamp_scene_cues(scene: dict, dur_ms: int):
    dur_sec = max(0.6, dur_ms / 1000.0)
    safe_max = max(0.2, dur_sec - 0.5)
    if scene.get("callout") and scene["callout"].get("delaySec", 0) > safe_max:
        scene["callout"]["delaySec"] = round(dur_sec * 0.4, 2)
    if scene.get("endCard") and scene["endCard"].get("appearAtSec", 0) > dur_sec - 1.1:
        scene["endCard"]["appearAtSec"] = round(max(0.5, dur_sec * 0.52), 2)
    vis = scene.get("visual", {})
    if vis.get("kind") == "tv_chart_pan":
        zt = vis.get("zoomTarget")
        if zt and zt.get("startAtSec", 0) > dur_sec - 0.85:
            zt["startAtSec"] = round(max(0.2, dur_sec * 0.58), 2)
        if vis.get("impactAtSec") is not None and vis["impactAtSec"] > dur_sec - 0.7:
            vis["impactAtSec"] = round(max(0.3, dur_sec * 0.35), 2)
    elif vis.get("kind") == "tv_indicator_settings":
        if vis.get("openModalAtSec", 0) > dur_sec - 1.0:
            vis["openModalAtSec"] = round(max(0.4, dur_sec * 0.45), 2)
    for cue in scene.get("sfx", []):
        if cue.get("atSec", 0) > safe_max:
            cue["atSec"] = round(safe_max, 2)


def align_project_offline(
    project_json: Path,
    out_active_json: Path,
    work_audio_dir: Path,
    voice_file: Path | None = None,
    no_voice: bool = False,
    per_scene_audio: dict[str, str] | None = None,
    voice_provider: str | None = None,
) -> dict:
    project = json.loads(project_json.read_text(encoding="utf-8"))
    scenes = project.get("scenes", [])
    work_audio_dir.mkdir(parents=True, exist_ok=True)
    total_ms = 0

    if per_scene_audio and not no_voice:
        for idx, sc in enumerate(scenes):
            sid = sc["id"]
            deliv = sc.get("delivery") or {}
            default_before = 180 if (deliv.get("tone") == "warning" or sc.get("mood") == "warning") else 0
            default_after = 500 if idx == len(scenes) - 1 else (220 if (deliv.get("tone") == "warning" or sc.get("mood") == "warning") else 140)
            pad_before = max(0, min(600, int(deliv.get("pauseBeforeMs", default_before))))
            pad_after = max(80, min(900, int(deliv.get("pauseAfterMs", default_after))))
            raw_p = Path(per_scene_audio[sid])
            sc_wav = work_audio_dir / f"{sid}_padded.wav"
            filters = []
            if pad_before > 0:
                filters.append(f"adelay={pad_before}:all=1")
            filters.append(f"apad=pad_dur={pad_after / 1000.0:.3f}")
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error",
                    "-i", str(raw_p),
                    "-af", ",".join(filters),
                    "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
                    str(sc_wav),
                ],
                check=True,
            )
            dur_ms = probe_duration_ms(sc_wav)
            sc["audioFile"] = str(sc_wav)
            sc["durationMs"] = dur_ms
            sc["subtitles"] = build_subtitles(
                sc["narration"],
                dur_ms,
                sc.get("highlightWords", []),
                pad_tail_ms=pad_after,
                pad_lead_ms=pad_before,
            )
            clamp_scene_cues(sc, dur_ms)
            total_ms += dur_ms
            print(f"  [{idx+1}/{len(scenes)}] {sid:<20} -> {dur_ms/1000:.2f}s (lead={pad_before}ms, tail={pad_after}ms) | {len(sc['subtitles'])} pills")
        project.setdefault("voice", {})["provider"] = voice_provider or "vieneu-v4-auto"
    elif voice_file and not no_voice:
        mastered = work_audio_dir / "_mastered_full.wav"
        print(f"==> Mastering uploaded voice offline: {voice_file.name}")
        master_audio(voice_file, mastered, enhance=True)
        full_dur_ms = probe_duration_ms(mastered)
        gaps = detect_silence_midpoints_ms(mastered)
        print(f"    Duration: {full_dur_ms/1000:.2f}s | Detected {len(gaps)} natural pause gaps")

        cuts = compute_scene_cuts_ms([s["narration"] for s in scenes], full_dur_ms, gaps)
        for idx, (sc, (s_ms, e_ms)) in enumerate(zip(scenes, cuts)):
            sid = sc["id"]
            sc_wav = work_audio_dir / f"{sid}.wav"
            pad = 500 if idx == len(scenes) - 1 else 120
            slice_wav(mastered, sc_wav, s_ms, e_ms, pad_tail_ms=pad)
            dur_ms = probe_duration_ms(sc_wav)
            sc["audioFile"] = str(sc_wav)
            sc["durationMs"] = dur_ms
            sc["subtitles"] = build_subtitles(sc["narration"], dur_ms, sc.get("highlightWords", []), pad_tail_ms=pad)
            clamp_scene_cues(sc, dur_ms)
            total_ms += dur_ms
            print(f"  [{idx+1}/{len(scenes)}] {sid:<20} -> {dur_ms/1000:.2f}s | {len(sc['subtitles'])} pills")
        mastered.unlink(missing_ok=True)
        project.setdefault("voice", {})["provider"] = voice_provider or "uploaded-voice-offline"
    else:
        for idx, sc in enumerate(scenes):
            sid = sc["id"]
            if sc.get("customAudioFile") and not no_voice:
                src = Path(sc["customAudioFile"]).expanduser().resolve()
                sc_wav = work_audio_dir / f"{sid}.wav"
                master_audio(src, sc_wav, enhance=True)
                dur_ms = probe_duration_ms(sc_wav)
                sc["audioFile"] = str(sc_wav)
            else:
                wc = max(4, len(sc["narration"].split()))
                dur_ms = int(round((wc / 4.2) * 1000)) + (500 if idx == len(scenes) - 1 else 250)
                sc["audioFile"] = None
            pad = 500 if idx == len(scenes) - 1 else 120
            sc["durationMs"] = dur_ms
            sc["subtitles"] = build_subtitles(sc["narration"], dur_ms, sc.get("highlightWords", []), pad_tail_ms=pad)
            clamp_scene_cues(sc, dur_ms)
            total_ms += dur_ms
            print(f"  [{idx+1}/{len(scenes)}] {sid:<20} -> {dur_ms/1000:.2f}s (draft timing)")
        if no_voice:
            project.setdefault("voice", {})["provider"] = "visual-draft"

    out_active_json.parent.mkdir(parents=True, exist_ok=True)
    out_active_json.write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✓ Alignment complete: {total_ms/1000:.2f}s -> {out_active_json}")
    return project


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/align_offline_voice.py <project.json> [--voice <audio>] [--no-voice] [--out <active.json>]")
        sys.exit(1)
    args = sys.argv[1:]
    proj = Path(args[0]).resolve()
    voice_p = None
    out_p = proj.parent / f".{proj.stem}_active.json"
    no_v = "--no-voice" in args
    if "--voice" in args:
        voice_p = Path(args[args.index("--voice") + 1]).expanduser().resolve()
    if "--out" in args:
        out_p = Path(args[args.index("--out") + 1]).expanduser().resolve()
    align_project_offline(proj, out_p, out_p.parent / f"_audio_{proj.stem}", voice_file=voice_p, no_voice=no_v)
