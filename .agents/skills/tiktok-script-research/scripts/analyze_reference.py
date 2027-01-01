#!/usr/bin/env python3
"""
Reference & Batch Competitor Video Deconstructor (Track 2 Research Tool):
Supports BOTH:
  - Single link / local MP4:
      python3 scripts/analyze_reference.py "https://vt.tiktok.com/..."
  - Batch 5-10 competitor links (CLI args or --file links.txt):
      python3 scripts/analyze_reference.py url1 url2 url3 ...
      python3 scripts/analyze_reference.py --file research/competitor_links.txt

Downloads via yt-dlp, transcribes Vietnamese audio with faster-whisper, computes
pacing metrics (duration, WPM, 4.5s Hook), and generates:
  - Per-video JSON: research/ref_<id>_analysis.json
  - Batch comparison matrix (when >= 2 videos): research/batch_<ts>_matrix.md & .json
"""
from datetime import datetime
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
    info_files = sorted(
        out_dir.glob("ref_*.info.json"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not info_files:
        raise FileNotFoundError("yt-dlp did not produce an info.json file.")
    info_path = info_files[0]
    meta = json.loads(info_path.read_text(encoding="utf-8"))
    vid_id = meta.get("id", "video")
    candidates = [
        p
        for p in out_dir.glob(f"ref_{vid_id}.*")
        if not p.name.endswith(".info.json") and not p.name.endswith(".wav")
    ]
    if not candidates:
        raise FileNotFoundError(f"Downloaded media file for {vid_id} not found.")
    return candidates[0], meta


def analyze_single(source: str, model: WhisperModel) -> dict:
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
        "uploader": meta.get("uploader") or "local",
        "title": meta.get("title", media_path.stem),
        "description": meta.get("description") or "",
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
    print(
        f"    Saved: {out_json.name} | {dur_sec}s | {word_count} words ({wps} w/s)"
    )
    return brief


def write_batch_matrix(results: list[dict]) -> Path:
    research_dir = ROOT / "research"
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_out = research_dir / f"batch_{ts}_matrix.json"
    md_out = research_dir / f"batch_{ts}_matrix.md"

    json_out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    avg_dur = round(sum(r["pacing"]["durationSec"] for r in results) / len(results), 1)
    avg_wps = round(sum(r["pacing"]["wordsPerSec"] for r in results) / len(results), 2)

    lines = [
        f"# Ma Trận Phân Tích Video Đối Thủ ({len(results)} video)",
        "",
        f"- **Thời lượng trung bình:** `{avg_dur}s` | **Tốc độ đọc trung bình:** `{avg_wps} từ/giây`",
        "",
        "| # | Kênh | Thời lượng | Tốc độ (từ/s) | Views / Likes | Câu Hook 4.5s đầu |",
        "| :---: | :--- | :---: | :---: | :---: | :--- |",
    ]
    for i, r in enumerate(results, 1):
        st = r["stats"]
        vl = f"{st.get('views') or '-'} / {st.get('likes') or '-'}"
        hook = (r["pacing"]["hookPreview"] or "").replace("|", " ")[:90]
        lines.append(
            f"| {i} | `{r['uploader']}` | {r['pacing']['durationSec']}s | {r['pacing']['wordsPerSec']} | {vl} | {hook} |"
        )

    lines.extend(["", "## Toàn Văn Lời Thoại Từng Video", ""])
    for i, r in enumerate(results, 1):
        lines.append(f"### {i}. {r['title']} (`{r['uploader']}`)")
        lines.append(f"- Nguồn: `{r['source']}`")
        lines.append(f"> {r['fullTranscript']}")
        lines.append("")

    md_out.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n==> Batch Competitor Matrix saved -> {md_out}")
    return md_out


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)

    model_size = "small"
    sources: list[str] = []

    i = 0
    while i < len(args):
        if args[i] == "--model" and i + 1 < len(args):
            model_size = args[i + 1]
            i += 2
        elif args[i] == "--file" and i + 1 < len(args):
            p = Path(args[i + 1]).expanduser().resolve()
            for line in p.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    sources.append(line)
            i += 2
        else:
            sources.append(args[i])
            i += 1

    if not sources:
        print("No URLs or media paths provided.")
        sys.exit(1)

    print(f"==> Loading faster-whisper '{model_size}' (int8 CPU) once for {len(sources)} source(s)...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    results = []
    for idx, src in enumerate(sources, 1):
        print(f"\n[{idx}/{len(sources)}] Analyzing: {src}")
        try:
            results.append(analyze_single(src, model))
        except Exception as e:
            print(f"    ✗ Failed ({src}): {e}")

    if len(results) >= 2:
        write_batch_matrix(results)
    elif not results:
        sys.exit(1)


if __name__ == "__main__":
    main()
