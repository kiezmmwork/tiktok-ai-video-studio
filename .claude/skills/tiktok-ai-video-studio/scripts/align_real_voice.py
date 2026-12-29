#!/usr/bin/env python3
"""
Real-Voice Auto-Sync Module:
1. Masters raw phone/mic recordings (denoise, EQ, compression, loudness normalization).
2. Runs local faster-whisper (Vietnamese) with word-level timestamps & script prompt hinting.
3. Aligns the single continuous recording to multi-scene script boundaries via monotonic DP.
4. Slices crisp per-scene MP3 files, rescales timed visual cues safely, and syncs subtitles.
"""
from difflib import SequenceMatcher
import re
import subprocess
import unicodedata
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from faster_whisper import WhisperModel


def normalize_token(word: str) -> str:
    w = word.lower().strip()
    w = re.sub(r"[^\w\sÀ-ỹ]", "", w)
    # Strip Vietnamese diacritics for robust fuzzy matching against Whisper output
    w_ascii = "".join(
        ch for ch in unicodedata.normalize("NFD", w) if unicodedata.category(ch) != "Mn"
    )
    return w_ascii.replace("đ", "d")


def master_voice_audio(
    input_media: Path,
    mastered_wav: Path,
    whisper_wav: Path,
    enhance: bool = True,
):
    """Extract audio from any audio/video file, apply studio mastering, and export 16kHz mono for Whisper."""
    mastered_wav.parent.mkdir(parents=True, exist_ok=True)
    if enhance:
        af = (
            "highpass=f=85,"
            "lowpass=f=12500,"
            "afftdn=nf=-25,"
            "acompressor=threshold=-18dB:ratio=3:attack=10:release=120:makeup=2,"
            "loudnorm=I=-16:TP=-1.5:LRA=11"
        )
    else:
        af = "loudnorm=I=-16:TP=-1.5:LRA=11"

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(input_media),
            "-vn",
            "-af",
            af,
            "-ar",
            "44100",
            "-ac",
            "2",
            str(mastered_wav),
        ],
        check=True,
    )

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(mastered_wav),
            "-ar",
            "16000",
            "-ac",
            "1",
            str(whisper_wav),
        ],
        check=True,
    )


def transcribe_words(
    whisper_wav: Path,
    initial_prompt: str,
    model_size: str = "small",
) -> list[dict]:
    """Run local faster-whisper on CPU using pre-decoded 16kHz float32 PCM and return word timestamps in ms."""
    print(f"    Loading faster-whisper '{model_size}' (int8 CPU)...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    _, pcm = wavfile.read(str(whisper_wav))
    audio_f32 = pcm.astype(np.float32) / 32768.0
    segments, info = model.transcribe(
        audio_f32,
        language="vi",
        word_timestamps=True,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 250},
        initial_prompt=initial_prompt,
    )
    words = []
    for seg in segments:
        if not seg.words:
            continue
        for w in seg.words:
            txt = w.word.strip()
            if not txt:
                continue
            words.append(
                {
                    "word": txt,
                    "norm": normalize_token(txt),
                    "startMs": int(round(w.start * 1000)),
                    "endMs": int(round(w.end * 1000)),
                }
            )
    print(
        f"    Transcribed {len(words)} words (detected={info.language}, prob={info.language_probability:.2f})"
    )
    return words


def segment_words_to_scenes(
    spoken_words: list[dict],
    scene_narrations: list[str],
) -> list[tuple[int, int]]:
    """
    Monotonic Dynamic Programming alignment:
    Splits spoken_words[0..M] into N contiguous spans matching scene_narrations[0..N-1],
    even if the user improvises or adds filler words.
    Returns list of (start_word_idx, end_word_idx_exclusive) per scene.
    """
    n_scenes = len(scene_narrations)
    m_words = len(spoken_words)
    if n_scenes == 1:
        return [(0, m_words)]
    if m_words < n_scenes:
        # Degenerate fallback: proportional split
        return [
            (
                int(round(i * m_words / n_scenes)),
                int(round((i + 1) * m_words / n_scenes)),
            )
            for i in range(n_scenes)
        ]

    scene_norm_texts = [
        " ".join(normalize_token(t) for t in narr.split() if normalize_token(t))
        for narr in scene_narrations
    ]
    scene_word_lens = [max(1, len(s.split())) for s in scene_norm_texts]
    total_expected = sum(scene_word_lens)
    spoken_norms = [w["norm"] for w in spoken_words]

    # Prefix cumulative expected ratio to guide DP search window & keep O(N*M^2) instant
    cum_ratios = [0.0]
    acc = 0
    for l in scene_word_lens:
        acc += l
        cum_ratios.append(acc / total_expected)

    NEG_INF = -1e9
    dp = [[NEG_INF] * (m_words + 1) for _ in range(n_scenes + 1)]
    back = [[-1] * (m_words + 1) for _ in range(n_scenes + 1)]
    dp[0][0] = 0.0

    for i in range(1, n_scenes + 1):
        exp_text = scene_norm_texts[i - 1]
        exp_len = max(1, round(scene_word_lens[i - 1] * (m_words / total_expected)))
        min_j = i
        max_j = m_words - (n_scenes - i)
        # Allow generous search window around expected cumulative position
        est_end = int(round(cum_ratios[i] * m_words))
        lo_j = max(min_j, est_end - max(14, int(m_words * 0.25)))
        hi_j = min(max_j, est_end + max(14, int(m_words * 0.25)))
        if i == n_scenes:
            lo_j = hi_j = m_words

        for j in range(lo_j, hi_j + 1):
            best_score = NEG_INF
            best_k = -1
            lo_k = max(i - 1, j - max(exp_len * 3, 25))
            hi_k = min(j - 1, j - max(1, exp_len // 3))
            if i == 1:
                lo_k = hi_k = 0
            for k in range(lo_k, hi_k + 1):
                if dp[i - 1][k] <= NEG_INF / 2:
                    continue
                cand_text = " ".join(spoken_norms[k:j])
                sim = SequenceMatcher(None, exp_text, cand_text).ratio()
                # Mild length regularization so boundaries stay natural
                len_diff = abs((j - k) - exp_len) / max(exp_len, 4)
                # Slight bonus if boundary lands on a real silence gap (>= 160ms)
                pause_bonus = 0.0
                if j < m_words:
                    gap_ms = spoken_words[j]["startMs"] - spoken_words[j - 1]["endMs"]
                    if gap_ms >= 150:
                        pause_bonus = min(0.12, gap_ms / 2500.0)
                score = dp[i - 1][k] + sim * 2.0 - len_diff * 0.22 + pause_bonus
                if score > best_score:
                    best_score = score
                    best_k = k
            dp[i][j] = best_score
            back[i][j] = best_k

    # Backtrack boundaries
    spans = []
    cur = m_words
    for i in range(n_scenes, 0, -1):
        prev = back[i][cur]
        if prev < 0:
            # Fallback proportional if window missed
            prev = int(round((i - 1) * m_words / n_scenes))
        spans.append((prev, cur))
        cur = prev
    spans.reverse()
    return spans


def slice_scene_audio(
    mastered_wav: Path,
    out_mp3: Path,
    start_ms: int,
    end_ms: int,
    pad_tail_ms: int = 120,
):
    """Slice mastered WAV cleanly and trim leading/trailing dead air."""
    start_sec = max(0.0, start_ms / 1000.0)
    dur_sec = max(0.25, (end_ms - start_ms) / 1000.0)
    pad_sec = pad_tail_ms / 1000.0
    af = (
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB,"
        "areverse,"
        f"apad=pad_dur={pad_sec:.3f}"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-ss",
            f"{start_sec:.3f}",
            "-t",
            f"{dur_sec:.3f}",
            "-i",
            str(mastered_wav),
            "-af",
            af,
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(out_mp3),
        ],
        check=True,
    )


def clamp_scene_cues_to_duration(scene: dict, dur_ms: int):
    """
    Safely rescale/clamp scene animation triggers (zoom, modal, callout, endCard, SFX)
    so nothing triggers past the end of the user's real voice duration.
    """
    dur_sec = max(0.6, dur_ms / 1000.0)
    safe_max = max(0.2, dur_sec - 0.55)

    callout = scene.get("callout")
    if callout and callout.get("delaySec", 0) > safe_max:
        callout["delaySec"] = round(dur_sec * 0.42, 2)

    end_card = scene.get("endCard")
    if end_card and end_card.get("appearAtSec", 0) > dur_sec - 1.2:
        end_card["appearAtSec"] = round(max(0.5, dur_sec * 0.52), 2)

    visual = scene.get("visual", {})
    if visual.get("kind") == "tv_chart_pan":
        zt = visual.get("zoomTarget")
        if zt and zt.get("startAtSec", 0) > dur_sec - 0.9:
            zt["startAtSec"] = round(max(0.2, dur_sec * 0.58), 2)
        if visual.get("impactAtSec") is not None and visual["impactAtSec"] > dur_sec - 0.8:
            visual["impactAtSec"] = round(max(0.3, dur_sec * 0.35), 2)
    elif visual.get("kind") == "tv_indicator_settings":
        if visual.get("openModalAtSec", 0) > dur_sec - 1.1:
            visual["openModalAtSec"] = round(max(0.4, dur_sec * 0.45), 2)

    for cue in scene.get("sfx", []):
        if cue.get("atSec", 0) > safe_max:
            cue["atSec"] = round(safe_max, 2)
