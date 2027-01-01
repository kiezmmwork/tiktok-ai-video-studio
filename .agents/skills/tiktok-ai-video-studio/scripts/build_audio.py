#!/usr/bin/env python3
"""
Automated TTS + Silence Trimming + Subtitle Alignment Pipeline.
Reads a project JSON file, synthesizes Vietnamese narration per scene using Edge-TTS
(easily extensible to ElevenLabs / Gemini TTS), trims dead silence for snappy TikTok pacing,
computes tightly synced subtitle chunks with keyword highlighting, and writes
src/generated/active-project.json for Remotion rendering.
"""
import asyncio
import json
import os
import re
import subprocess
import sys
from pathlib import Path
import edge_tts

ROOT = Path(__file__).resolve().parent.parent


def probe_duration_ms(audio_path: Path) -> int:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(audio_path),
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return int(round(float(out) * 1000))


def parse_rate_to_tempo(rate: str) -> float:
    m = re.match(r"^([+-]?\d+)%$", rate.strip())
    if not m:
        return 1.12
    pct = int(m.group(1))
    return max(0.75, min(1.5, 1.0 + pct / 100.0))


def trim_silence(
    raw_mp3: Path,
    clean_mp3: Path,
    tempo: float = 1.12,
    pad_tail_ms: int = 120,
):
    """Trim leading/trailing dead air, apply natural tempo speedup, and add a crisp tail pad."""
    pad_sec = pad_tail_ms / 1000.0
    af = (
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-42dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-42dB,"
        "areverse,"
        f"atempo={tempo:.3f},"
        f"apad=pad_dur={pad_sec:.3f}"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(raw_mp3),
            "-af",
            af,
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(clean_mp3),
        ],
        check=True,
    )


# Phonetic overrides so Vietnamese Edge-TTS pronounces English terms naturally
# while subtitles keep the exact original spelling.
VI_TTS_PHONETICS: dict[str, str] = {
    "TradingView": "Trây đinh viu",
    "UT Bot": "U Tê Bót",
    "QuantNomad": "Quăn Nô Mát",
    "XAUUSD": "vàng X A U",
    "Forex": "Pho rếch",
    "Crypto": "Cờ ríp tô",
    "RSI": "Rờ Ét I",
    "MACD": "Mờ A Cê Đê",
    "EMA": "E Mờ A",
    "ATR": "A Tê Rờ",
    "Heikin Ashi": "Hây kin A si",
    "Binance": "Bai nen",
    "ChatGPT": "Chát Gi Pi Ti",
}

# Common Vietnamese 2-word compounds that should never be split across caption pills
PROTECTED_VI_PHRASES = [
    "điện thoại", "chỉ báo", "tác giả", "tài khoản", "biểu đồ",
    "giao dịch", "miễn phí", "tìm kiếm", "bố cục", "thông số",
    "vào lệnh", "trùng tên", "mặc định", "màn hình", "bước đầu tiên",
    "tiếp theo", "video sau", "lần sau", "đăng nhập", "góc trên",
    "mọi người", "hướng dẫn", "chỉnh sửa", "cài lại", "từ đầu",
]


def apply_vietnamese_phonetics(text: str) -> str:
    out = text
    for term in sorted(VI_TTS_PHONETICS.keys(), key=len, reverse=True):
        out = re.sub(
            re.escape(term),
            VI_TTS_PHONETICS[term],
            out,
            flags=re.IGNORECASE,
        )
    return out


def split_into_subtitle_chunks(
    text: str,
    highlight_words: list[str] | None = None,
    max_words: int = 6,
) -> list[str]:
    """
    Split Vietnamese narration into punchy 3-6 word TikTok caption pills,
    never breaking inside highlight keywords or common Vietnamese compound nouns.
    """
    protected = list(PROTECTED_VI_PHRASES) + list(highlight_words or [])
    protected = sorted({p.strip() for p in protected if " " in p.strip()}, key=len, reverse=True)

    clauses = [c.strip() for c in re.split(r"(?<=[.,!?;:])\s+", text.strip()) if c.strip()]
    chunks: list[str] = []

    for clause in clauses:
        clean = re.sub(r"[.,;:]+$", "", clause).strip()
        if not clean:
            continue

        # Glue protected multi-word phrases into atomic tokens temporarily
        glued = clean
        for p in protected:
            glued = re.sub(
                re.escape(p),
                lambda m: m.group(0).replace(" ", "\u00A0"),
                glued,
                flags=re.IGNORECASE,
            )

        tokens = glued.split(" ")
        word_counts = [t.count("\u00A0") + 1 for t in tokens]
        total_w = sum(word_counts)

        if total_w <= max_words:
            chunks.append(clean)
            continue

        # Greedily pack atomic tokens into balanced pills without breaking glued phrases
        target_parts = (total_w + max_words - 1) // max_words
        target_w = total_w / target_parts
        cur: list[str] = []
        cur_w = 0
        for tok, w in zip(tokens, word_counts):
            if cur and (cur_w + w > max_words or (cur_w >= target_w - 0.5 and cur_w + w > target_w + 0.8)):
                chunks.append(" ".join(cur).replace("\u00A0", " "))
                cur = [tok]
                cur_w = w
            else:
                cur.append(tok)
                cur_w += w
        if cur:
            chunks.append(" ".join(cur).replace("\u00A0", " "))
    return chunks


def align_chunks_with_boundaries(
    chunks: list[str],
    word_boundaries: list[dict],
    total_duration_ms: int,
    highlight_words: list[str],
    pad_tail_ms: int = 120,
) -> list[dict]:
    """
    Align subtitle chunks to real TTS word boundaries when available,
    falling back gracefully to character-length-weighted timing scaled to the
    exact trimmed audio duration.
    """
    effective_ms = max(400, total_duration_ms - pad_tail_ms)

    if word_boundaries and len(word_boundaries) >= len(chunks):
        # Map boundaries proportionally by word count, scaled to effective_ms
        raw_start = word_boundaries[0]["startMs"]
        raw_end = max(word_boundaries[-1]["endMs"], raw_start + 1)
        scale = effective_ms / (raw_end - raw_start)

        total_words = sum(len(c.split()) for c in chunks)
        wb_count = len(word_boundaries)
        results = []
        word_cursor = 0
        for idx, chunk in enumerate(chunks):
            cw = len(chunk.split())
            b_start_i = min(int(round(word_cursor / max(total_words, 1) * wb_count)), wb_count - 1)
            word_cursor += cw
            b_end_i = min(
                max(b_start_i, int(round(word_cursor / max(total_words, 1) * wb_count)) - 1),
                wb_count - 1,
            )
            s_ms = int(round((word_boundaries[b_start_i]["startMs"] - raw_start) * scale))
            e_ms = int(round((word_boundaries[b_end_i]["endMs"] - raw_start) * scale))
            if idx == len(chunks) - 1:
                e_ms = effective_ms
            results.append(
                {
                    "text": chunk,
                    "startMs": max(0, s_ms),
                    "endMs": max(s_ms + 180, e_ms),
                    "highlightWords": highlight_words,
                }
            )
        # Ensure gapless continuous subtitle flow
        for i in range(len(results) - 1):
            results[i]["endMs"] = max(results[i]["startMs"] + 150, results[i + 1]["startMs"])
        return results

    # Fallback: character-weighted timing (super accurate for Vietnamese syllable cadence)
    weights = [max(4, len(re.sub(r"\s+", "", c)) + c.count(" ") * 1.2) for c in chunks]
    total_w = sum(weights)
    cursor = 0.0
    results = []
    for idx, (chunk, w) in enumerate(zip(chunks, weights)):
        dur = (w / total_w) * effective_ms
        s_ms = int(round(cursor))
        cursor += dur
        e_ms = effective_ms if idx == len(chunks) - 1 else int(round(cursor))
        results.append(
            {
                "text": chunk,
                "startMs": s_ms,
                "endMs": max(s_ms + 180, e_ms),
                "highlightWords": highlight_words,
            }
        )
    return results


async def synthesize_scene_edge_tts(
    text: str,
    voice_id: str,
    out_raw: Path,
) -> list[dict]:
    last_err = None
    for attempt in range(3):
        try:
            communicate = edge_tts.Communicate(text=text, voice=voice_id)
            word_boundaries = []
            with open(out_raw, "wb") as f:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        start_ms = int(chunk["offset"] / 10000)
                        dur_ms = int(chunk["duration"] / 10000)
                        word_boundaries.append(
                            {
                                "word": chunk["text"],
                                "startMs": start_ms,
                                "endMs": start_ms + dur_ms,
                            }
                        )
            return word_boundaries
        except Exception as e:
            last_err = e
            await asyncio.sleep(1.0 * (attempt + 1))
    raise RuntimeError(f"Edge-TTS failed after 3 attempts: {last_err}")


from align_real_voice import (
    clamp_scene_cues_to_duration,
    master_voice_audio,
    segment_words_to_scenes,
    slice_scene_audio,
    transcribe_words,
)


def build_custom_audio_project(project: dict, custom_audio_path: Path, scene_audio_dir: Path):
    voice_cfg = project.get("voice", {})
    enhance = voice_cfg.get("enhanceAudio", True)
    whisper_model = voice_cfg.get("whisperModel", "small")

    mastered_wav = scene_audio_dir / "_mastered_full.wav"
    whisper_wav = scene_audio_dir / "_whisper_16k.wav"

    print(f"==> Mastering real voice recording: {custom_audio_path}")
    master_voice_audio(custom_audio_path, mastered_wav, whisper_wav, enhance=enhance)
    full_dur_ms = probe_duration_ms(mastered_wav)
    print(f"    Mastered duration: {full_dur_ms/1000:.2f}s")

    full_script = " ".join(s["narration"].strip() for s in project["scenes"])
    spoken_words = transcribe_words(whisper_wav, initial_prompt=full_script, model_size=whisper_model)
    narrations = [s["narration"].strip() for s in project["scenes"]]
    spans = segment_words_to_scenes(spoken_words, narrations)

    proj_id = project["id"]
    total_ms = 0
    for idx, (scene, (w0, w1)) in enumerate(zip(project["scenes"], spans)):
        sid = scene["id"]
        narration = scene["narration"].strip()
        clean_mp3 = scene_audio_dir / f"{sid}.mp3"

        # Compute clean cut boundaries using silence gap midpoints
        if w0 < w1 and w0 < len(spoken_words):
            if idx == 0:
                cut_start_ms = max(0, spoken_words[w0]["startMs"] - 60)
            else:
                prev_end = spoken_words[w0 - 1]["endMs"] if w0 > 0 else 0
                cur_start = spoken_words[w0]["startMs"]
                cut_start_ms = (prev_end + cur_start) // 2 if cur_start >= prev_end else cur_start

            if idx == len(project["scenes"]) - 1:
                cut_end_ms = min(full_dur_ms, spoken_words[w1 - 1]["endMs"] + 120)
            else:
                cur_end = spoken_words[w1 - 1]["endMs"]
                next_start = spoken_words[w1]["startMs"] if w1 < len(spoken_words) else full_dur_ms
                cut_end_ms = (cur_end + next_start) // 2 if next_start >= cur_end else cur_end

            scene_wb = [
                {
                    "word": w["word"],
                    "startMs": max(0, w["startMs"] - cut_start_ms),
                    "endMs": max(0, w["endMs"] - cut_start_ms),
                }
                for w in spoken_words[w0:w1]
            ]
        else:
            # Fallback proportional slice if Whisper returned empty span
            cut_start_ms = int(round(idx * full_dur_ms / len(project["scenes"])))
            cut_end_ms = int(round((idx + 1) * full_dur_ms / len(project["scenes"])))
            scene_wb = []

        pad_tail = 550 if idx == len(project["scenes"]) - 1 else 130
        slice_scene_audio(mastered_wav, clean_mp3, cut_start_ms, cut_end_ms, pad_tail_ms=pad_tail)

        dur_ms = probe_duration_ms(clean_mp3)
        chunks = split_into_subtitle_chunks(
            narration,
            highlight_words=scene.get("highlightWords", []),
            max_words=6,
        )
        subtitles = align_chunks_with_boundaries(
            chunks=chunks,
            word_boundaries=scene_wb,
            total_duration_ms=dur_ms,
            highlight_words=scene.get("highlightWords", []),
            pad_tail_ms=pad_tail,
        )

        scene["audioFile"] = f"audio/scenes/{proj_id}/{sid}.mp3"
        scene["durationMs"] = dur_ms
        scene["subtitles"] = subtitles
        clamp_scene_cues_to_duration(scene, dur_ms)
        total_ms += dur_ms

        recognized_preview = " ".join(w["word"] for w in spoken_words[w0:w1])[:55]
        print(
            f"[{idx+1}/{len(project['scenes'])}] REAL VOICE: {sid} -> {dur_ms/1000:.2f}s | {len(subtitles)} pills | matched: \"{recognized_preview}...\""
        )

    mastered_wav.unlink(missing_ok=True)
    whisper_wav.unlink(missing_ok=True)
    return total_ms


VIENEU_HOME = Path(os.environ.get("VIENEU_HOME", Path.home() / ".tiktok-voice-bank"))
VIENEU_BIN = VIENEU_HOME / "bin" / "vieneu"


def synthesize_scene_vieneu(
    text: str,
    voice_id: str,
    out_wav: Path,
    model: str = "q8",
    speed: float = 1.12,
    style: str = "auto",
):
    if not VIENEU_BIN.exists():
        raise FileNotFoundError(
            f"VieNeu binary not found at {VIENEU_BIN}. Install with: bash scripts/setup_vieneu.sh"
        )
    env = os.environ.copy()
    env["VIENEU_HOME"] = str(VIENEU_HOME)
    env["VIENEU_MODEL"] = model
    cmd = [
        str(VIENEU_BIN),
        "speak",
        "--model",
        model,
        "-v",
        voice_id,
        "--speed",
        f"{max(0.6, min(1.8, speed)):.2f}",
        "--style",
        style,
        "--clone-candidates",
        "1",
        "-t",
        text,
        "-o",
        str(out_wav),
    ]
    subprocess.run(cmd, env=env, check=True, stdout=subprocess.DEVNULL)


def trim_wav_to_mp3(raw_wav: Path, clean_mp3: Path, pad_tail_ms: int = 130):
    """Trim leading/trailing silence from 48kHz VieNeu WAV and export crisp 192k MP3."""
    pad_sec = pad_tail_ms / 1000.0
    af = (
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB,"
        "areverse,"
        f"apad=pad_dur={pad_sec:.3f}"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(raw_wav),
            "-af",
            af,
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(clean_mp3),
        ],
        check=True,
    )


async def build_project(
    project_json_path: Path,
    voice_override: Path | None = None,
    voice_profile_override: str | None = None,
    provider_override: str | None = None,
):
    with open(project_json_path, "r", encoding="utf-8") as f:
        project = json.load(f)

    proj_id = project["id"]
    voice_cfg = project.setdefault("voice", {})
    if provider_override:
        voice_cfg["provider"] = provider_override
    if voice_profile_override:
        voice_cfg["voiceId"] = voice_profile_override
        if not provider_override:
            voice_cfg["provider"] = "vieneu-rust"

    provider = voice_cfg.get("provider", "vieneu-rust")
    voice_id = voice_cfg.get("voiceId", "truc_ly" if provider == "vieneu-rust" else "vi-VN-HoaiMyNeural")
    vieneu_model = voice_cfg.get("vieneuModel", os.environ.get("VIENEU_MODEL", "q8"))
    vieneu_speed = float(voice_cfg.get("speed", 1.12))
    vieneu_style = voice_cfg.get("style", "auto")
    tempo = parse_rate_to_tempo(voice_cfg.get("rate", "+14%"))

    # Auto-fallback if VieNeu binary is not yet installed
    if provider == "vieneu-rust" and not VIENEU_BIN.exists():
        print(
            f"⚠ VieNeu binary not installed at {VIENEU_BIN} (run 'bash scripts/setup_vieneu.sh' for offline 48kHz + cloning)."
        )
        print("  -> Falling back automatically to Edge-TTS...")
        provider = "edge-tts"
        voice_cfg["provider"] = "edge-tts"
        if not voice_id.startswith("vi-VN-") and not voice_id.startswith("en-"):
            voice_id = "vi-VN-HoaiMyNeural"
            voice_cfg["voiceId"] = voice_id

    scene_audio_dir = ROOT / "public" / "audio" / "scenes" / proj_id
    scene_audio_dir.mkdir(parents=True, exist_ok=True)

    custom_audio = voice_override
    if custom_audio is None and provider == "custom-audio" and voice_cfg.get("customAudioPath"):
        custom_audio = Path(voice_cfg["customAudioPath"]).expanduser().resolve()

    if custom_audio is not None:
        if not custom_audio.exists():
            raise FileNotFoundError(f"Custom voice file not found: {custom_audio}")
        voice_cfg["provider"] = "custom-audio"
        voice_cfg["customAudioPath"] = str(custom_audio)
        total_ms = build_custom_audio_project(project, custom_audio, scene_audio_dir)
    else:
        total_ms = 0
        for idx, scene in enumerate(project["scenes"]):
            sid = scene["id"]
            narration = scene["narration"].strip()
            raw_mp3 = scene_audio_dir / f"{sid}_raw.mp3"
            raw_wav = scene_audio_dir / f"{sid}_raw.wav"
            clean_mp3 = scene_audio_dir / f"{sid}.mp3"
            pad_tail = 550 if idx == len(project["scenes"]) - 1 else 130
            wb: list[dict] = []

            if scene.get("customAudioFile"):
                src_audio = Path(scene["customAudioFile"]).expanduser().resolve()
                m_wav = scene_audio_dir / f"{sid}_m.wav"
                w_wav = scene_audio_dir / f"{sid}_16k.wav"
                master_voice_audio(src_audio, m_wav, w_wav, enhance=voice_cfg.get("enhanceAudio", True))
                wb = transcribe_words(w_wav, initial_prompt=narration, model_size=voice_cfg.get("whisperModel", "small"))
                slice_scene_audio(m_wav, clean_mp3, 0, probe_duration_ms(m_wav), pad_tail_ms=pad_tail)
                m_wav.unlink(missing_ok=True)
                w_wav.unlink(missing_ok=True)
            elif provider == "vieneu-rust":
                # VieNeu has built-in sea_g2p for Vietnamese+English; honor explicit scene.ttsText if provided
                tts_input = scene.get("ttsText") or narration
                print(f"[{idx+1}/{len(project['scenes'])}] VIENEU-48k ({voice_id}): {sid} -> {tts_input[:55]}...")
                synthesize_scene_vieneu(
                    tts_input,
                    voice_id=voice_id,
                    out_wav=raw_wav,
                    model=vieneu_model,
                    speed=vieneu_speed,
                    style=vieneu_style,
                )
                trim_wav_to_mp3(raw_wav, clean_mp3, pad_tail_ms=pad_tail)
                raw_wav.unlink(missing_ok=True)
            elif provider == "edge-tts":
                tts_input = scene.get("ttsText") or apply_vietnamese_phonetics(narration)
                print(f"[{idx+1}/{len(project['scenes'])}] EDGE-TTS ({voice_id}): {sid} -> {tts_input[:55]}...")
                try:
                    wb = await synthesize_scene_edge_tts(tts_input, voice_id, raw_mp3)
                    trim_silence(raw_mp3, clean_mp3, tempo=tempo, pad_tail_ms=pad_tail)
                    raw_mp3.unlink(missing_ok=True)
                except Exception as edge_err:
                    if VIENEU_BIN.exists():
                        print(f"  ⚠ Edge-TTS blocked/failed ({edge_err}) -> falling back to offline VieNeu-TTS-Rust (truc_ly)!")
                        fallback_vid = "hai_dang" if "NamMinh" in voice_id else "truc_ly"
                        synthesize_scene_vieneu(narration, fallback_vid, raw_wav, model=vieneu_model, speed=vieneu_speed)
                        trim_wav_to_mp3(raw_wav, clean_mp3, pad_tail_ms=pad_tail)
                        raw_wav.unlink(missing_ok=True)
                        voice_cfg["provider"] = "vieneu-rust"
                        voice_cfg["voiceId"] = fallback_vid
                    else:
                        raise
            else:
                raise NotImplementedError(
                    f"Provider '{provider}' not configured. Use 'vieneu-rust', 'custom-audio', or 'edge-tts'."
                )

            dur_ms = probe_duration_ms(clean_mp3)
            chunks = split_into_subtitle_chunks(
                narration,
                highlight_words=scene.get("highlightWords", []),
                max_words=6,
            )
            subtitles = align_chunks_with_boundaries(
                chunks=chunks,
                word_boundaries=wb,
                total_duration_ms=dur_ms,
                highlight_words=scene.get("highlightWords", []),
                pad_tail_ms=pad_tail,
            )

            scene["audioFile"] = f"audio/scenes/{proj_id}/{sid}.mp3"
            scene["durationMs"] = dur_ms
            scene["subtitles"] = subtitles
            clamp_scene_cues_to_duration(scene, dur_ms)
            total_ms += dur_ms
            print(f"    -> {dur_ms/1000:.2f}s | {len(subtitles)} subtitle pills")

    out_path = ROOT / "src" / "generated" / "active-project.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(project, f, ensure_ascii=False, indent=2)

    print(f"\nDone! Total duration: {total_ms/1000:.2f}s -> {out_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(
            "Usage: python3 scripts/build_audio.py projects/<name>.json "
            "[--voice /path/to/recording.m4a] [--voice-profile <vieneu_id>] [--provider vieneu-rust|edge-tts]"
        )
        sys.exit(1)
    proj_path = Path(sys.argv[1]).resolve()
    voice_arg = None
    profile_arg = None
    provider_arg = None
    if "--voice" in sys.argv:
        i = sys.argv.index("--voice")
        if i + 1 < len(sys.argv):
            voice_arg = Path(sys.argv[i + 1]).expanduser().resolve()
    if "--voice-profile" in sys.argv:
        i = sys.argv.index("--voice-profile")
        if i + 1 < len(sys.argv):
            profile_arg = sys.argv[i + 1]
    if "--provider" in sys.argv:
        i = sys.argv.index("--provider")
        if i + 1 < len(sys.argv):
            provider_arg = sys.argv[i + 1]
    asyncio.run(
        build_project(
            proj_path,
            voice_override=voice_arg,
            voice_profile_override=profile_arg,
            provider_override=provider_arg,
        )
    )
