#!/usr/bin/env python3
"""
Reference Video Deconstructor (Stage 0A Research Tool):
Downloads a reference TikTok/Shorts/Reels URL via yt-dlp (or reads a local MP4),
extracts metadata + transcribes spoken Vietnamese script with word timestamps
using local faster-whisper, computes pacing metrics (WPM, duration, hook speed),
and saves a structured brief under research/ for script remodeling.
"""
import json
import re
import subprocess
import sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from faster_whisper import WhisperModel

ROOT = Path(__file__).resolve().parent.parent


def extract_wav_16k(media_path: Path, wav_path: Path):
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(media_path),
            "-vn",
            "-ar",
            "16000",
            "-ac",
            "1",
            str(wav_path),
        ],
        check=True,
    )


def download_reference(url: str, out_dir: Path) -> tuple[Path, dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    tmpl = str(out_dir / "ref_%(id)s.%(ext)s")
    subprocess.run(
        [
            "yt-dlp",
            "--no-playlist",
            "--write-info-json",
            "-f",
            "mp4/best",
            "-o",
            tmpl,
            url,
        ],
        check=True,
    )
    info_files = sorted(out_dir.glob("ref_*.info.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not info_files:
        raise FileNotFoundError("yt-dlp did not produce an info.json file.")
    info_path = info_files[0]
    meta = json.loads(info_path.read_text(encoding="utf-8"))
    vid_id = meta.get("id", "video")
    candidates = [p for p in out_dir.glob(f"ref_{vid_id}.*") if not p.name.endswith(".info.json") and not p.name.endswith(".wav")]
    if not candidates:
        raise FileNotFoundError(f"Downloaded media file for {vid_id} not found.")
    return candidates[0], meta


def analyze_media(source: str, model_size: str = "small") -> Path:
    research_dir = ROOT / "research"
    tmp_dir = research_dir / "_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    meta = {}
    if source.startswith("http://") or source.startswith("https://"):
        print(f"==> Downloading reference video: {source}")
        media_path, meta = download_reference(source, tmp_dir)
        slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(meta.get("id", "ref")))
    else:
        media_path = Path(source).expanduser().resolve()
        if not media_path.exists():
            raise FileNotFoundError(f"Local media not found: {media_path}")
        slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", media_path.stem)

    wav_path = tmp_dir / f"{slug}_16k.wav"
    extract_wav_16k(media_path, wav_path)

    print(f"==> Transcribing reference audio with faster-whisper ({model_size})...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    _, pcm = wavfile.read(str(wav_path))
    audio_f32 = pcm.astype(np.float32) / 32768.0
    dur_sec = round(len(pcm) / 16000.0, 2)

    segments, info = model.transcribe(
        audio_f32,
        language="vi",
        word_timestamps=True,
        vad_filter=True,
    )

    timeline = []
    full_words = []
    hook_words = []
    for seg in segments:
        txt = seg.text.strip()
        if not txt:
            continue
        timeline.append(
            {
                "startSec": round(seg.start, 2),
                "endSec": round(seg.end, 2),
                "text": txt,
            }
        )
        words = txt.split()
        full_words.extend(words)
        if seg.start < 4.5:
            hook_words.extend(words)

    word_count = len(full_words)
    wps = round(word_count / max(dur_sec, 1.0), 2)

    brief = {
        "source": source,
        "id": meta.get("id", slug),
        "uploader": meta.get("uploader"),
        "title": meta.get("title", media_path.stem),
        "description": meta.get("description"),
        "stats": {
            "views": meta.get("view_count"),
            "likes": meta.get("like_count"),
            "comments": meta.get("comment_count"),
            "reposts": meta.get("repost_count"),
        },
        "pacing": {
            "durationSec": dur_sec,
            "wordCount": word_count,
            "wordsPerSec": wps,
            "hookPreview": " ".join(hook_words),
            "detectedLanguage": info.language,
        },
        "fullTranscript": " ".join(full_words),
        "timeline": timeline,
    }

    out_json = research_dir / f"ref_{slug}_analysis.json"
    out_json.write_text(json.dumps(brief, ensure_ascii=False, indent=2), encoding="utf-8")
    wav_path.unlink(missing_ok=True)
    print(f"==> Saved reference analysis: {out_json}")
    print(f"    Duration: {dur_sec}s | Words: {word_count} ({wps} words/s) | Segments: {len(timeline)}")
    return out_json


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/analyze_reference.py <tiktok_url_or_local_mp4> [whisper_model=small]")
        sys.exit(1)
    model_arg = sys.argv[2] if len(sys.argv) > 2 else "small"
    analyze_media(sys.argv[1], model_size=model_arg)
