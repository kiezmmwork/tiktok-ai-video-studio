#!/usr/bin/env python3
"""
Synthesizes crisp, copyright-free SFX and an uplifting tech/finance BGM loop
for automated TikTok tutorial videos.
"""
import os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR = 44100


def normalize_and_save(path: str, audio: np.ndarray, peak: float = 0.88):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    max_val = np.max(np.abs(audio))
    if max_val > 1e-6:
        audio = audio / max_val * peak
    pcm = np.int16(np.clip(audio, -1.0, 1.0) * 32767)
    wavfile.write(path, SR, pcm)


def bandpass(data: np.ndarray, low: float, high: float, order: int = 3):
    nyq = 0.5 * SR
    b, a = butter(order, [max(low / nyq, 0.001), min(high / nyq, 0.99)], btype="band")
    return lfilter(b, a, data)


def lowpass(data: np.ndarray, cutoff: float, order: int = 3):
    nyq = 0.5 * SR
    b, a = butter(order, min(cutoff / nyq, 0.99), btype="low")
    return lfilter(b, a, data)


def gen_whoosh(out_path: str):
    dur = 0.30
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(101)
    noise = rng.normal(0, 1, len(t))
    # Dynamic sweep by blending low-mid and high-mid filtered noise
    n_low = bandpass(noise, 180, 900, 2)
    n_mid = bandpass(noise, 900, 3200, 2)
    n_hi = bandpass(noise, 2400, 6500, 2)
    env = np.sin(np.pi * (t / dur)) ** 1.4
    sweep_hi = np.sin(np.pi * np.clip((t - 0.04) / (dur * 0.7), 0, 1)) ** 2
    sub = np.sin(2 * np.pi * (95 + 110 * np.sin(np.pi * t / dur)) * t) * 0.35
    sig = (n_low * 0.65 + n_mid * 0.9 + n_hi * 0.45 * sweep_hi + sub) * env
    normalize_and_save(out_path, sig, peak=0.82)


def gen_pop(out_path: str):
    dur = 0.14
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    # Rising pitch bubble pop
    freq = 320 + 620 * (1 - np.exp(-t * 28))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 26) * (1 - np.exp(-t * 220))
    sig = np.sin(phase) * env + 0.25 * np.sin(2 * phase) * np.exp(-t * 40)
    normalize_and_save(out_path, sig, peak=0.85)


def gen_confetti(out_path: str):
    dur = 0.65
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(202)
    # Soft party pop transient
    burst = bandpass(rng.normal(0, 1, len(t)), 600, 5000, 2) * np.exp(-t * 24) * 0.5
    # Bright major-9 chime arpeggio (C6, E6, G6, B6, D7)
    notes = [(0.00, 1046.5), (0.045, 1318.5), (0.09, 1568.0), (0.135, 1975.5), (0.18, 2349.3)]
    chimes = np.zeros_like(t)
    for start, f in notes:
        mask = t >= start
        dt = t[mask] - start
        tone = (np.sin(2 * np.pi * f * dt) + 0.3 * np.sin(4 * np.pi * f * dt)) * np.exp(-dt * 7.5)
        chimes[mask] += tone * 0.38
    normalize_and_save(out_path, burst + chimes, peak=0.85)


def gen_typing(out_path: str):
    dur = 1.15
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(303)
    sig = np.zeros_like(t)
    # 6 crisp keystroke taps matching "UT Bot"
    hits = [0.05, 0.21, 0.36, 0.54, 0.72, 0.90]
    for i, h in enumerate(hits):
        idx = int(h * SR)
        klen = int(0.045 * SR)
        if idx + klen >= len(sig):
            break
        kt = np.linspace(0, 0.045, klen, endpoint=False)
        click_noise = bandpass(rng.normal(0, 1, klen), 1400 + i * 90, 5800, 2)
        body = np.sin(2 * np.pi * (420 + (i % 3) * 45) * kt) * np.exp(-kt * 110)
        key = (click_noise * np.exp(-kt * 140) * 0.85 + body * 0.35)
        sig[idx : idx + klen] += key
    normalize_and_save(out_path, sig, peak=0.80)


def gen_alert(out_path: str):
    dur = 0.38
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    for start, f in [(0.0, 880.0), (0.12, 660.0)]:
        mask = t >= start
        dt = t[mask] - start
        tone = (
            np.sin(2 * np.pi * f * dt)
            + 0.35 * np.sin(2 * np.pi * f * 2 * dt)
        ) * np.exp(-dt * 12) * (1 - np.exp(-dt * 180))
        sig[mask] += tone
    normalize_and_save(out_path, sig, peak=0.82)


def gen_impact(out_path: str):
    dur = 0.50
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(404)
    # Deep cinematic sub drop (140Hz -> 42Hz) + crisp transient snap
    freq = 42 + 115 * np.exp(-t * 14)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t * 6.5)
    snap = bandpass(rng.normal(0, 1, len(t)), 800, 4500, 2) * np.exp(-t * 32) * 0.55
    normalize_and_save(out_path, sub * 0.9 + snap, peak=0.90)


def gen_click(out_path: str):
    dur = 0.08
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = np.sin(2 * np.pi * 1150 * t) * np.exp(-t * 95) + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 140) * 0.4
    normalize_and_save(out_path, sig, peak=0.78)


def gen_bgm_inspire(out_path: str):
    """48-second upbeat corporate/tech inspirational instrumental loop (112 BPM)."""
    bpm = 112.0
    beat = 60.0 / bpm
    bars = 22  # ~47s
    dur = bars * 4 * beat
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)

    # Chord progression: Am7 - Fmaj7 - Cmaj7 - Gsus4 (uplifting modern tech/finance vibe)
    chords = [
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [261.63, 329.63, 392.00, 493.88],  # Cmaj7
        [196.00, 261.63, 293.66, 392.00],  # Gsus4
    ]
    bass_roots = [110.0, 87.31, 130.81, 98.00]

    pad = np.zeros(n)
    pluck = np.zeros(n)
    bass = np.zeros(n)
    perc = np.zeros(n)

    rng = np.random.default_rng(777)

    for bar in range(bars):
        c_idx = bar % len(chords)
        notes = chords[c_idx]
        root = bass_roots[c_idx]
        bar_start = bar * 4 * beat
        bar_end = (bar + 1) * 4 * beat
        i0, i1 = int(bar_start * SR), min(int(bar_end * SR), n)
        bt = np.linspace(0, (i1 - i0) / SR, i1 - i0, endpoint=False)

        # Warm evolving electric pad
        bar_env = (1 - np.exp(-bt * 4.5)) * np.exp(-np.maximum(bt - (4 * beat - 0.25), 0) * 8)
        chord_wave = np.zeros_like(bt)
        for f in notes:
            chord_wave += (
                np.sin(2 * np.pi * f * bt) * 0.5
                + np.sin(2 * np.pi * (f * 1.003) * bt) * 0.25
                + np.sin(2 * np.pi * (f * 2.0) * bt) * 0.08
            )
        pad[i0:i1] += chord_wave * bar_env * 0.14

        # Subtle rhythmic muted guitar/marimba plucks on 8th-note grid
        pattern = [0, 2, 1, 3, 2, 1, 3, 2]
        for step, note_i in enumerate(pattern):
            st = bar_start + step * (beat / 2)
            si = int(st * SR)
            plen = int(0.32 * SR)
            if si + plen >= n:
                continue
            pt = np.linspace(0, 0.32, plen, endpoint=False)
            f = notes[note_i] * 2.0
            vel = 0.85 if step in (0, 3, 6) else 0.48
            tone = (
                np.sin(2 * np.pi * f * pt) + 0.25 * np.sin(4 * np.pi * f * pt)
            ) * np.exp(-pt * 11.0) * vel
            pluck[si : si + plen] += tone * 0.16

        # Soft pulsing bass on beats 1 and 3
        for b_off in (0.0, 2.0):
            bs = bar_start + b_off * beat
            bi = int(bs * SR)
            blen = int((1.8 * beat) * SR)
            if bi + blen >= n:
                continue
            bst = np.linspace(0, blen / SR, blen, endpoint=False)
            bwave = (np.sin(2 * np.pi * root * bst) + 0.2 * np.sin(4 * np.pi * root * bst)) * np.exp(-bst * 2.2)
            bass[bi : bi + blen] += bwave * 0.28

        # Gentle soft kick on 1, 3 and muted shaker on off-beats
        for b_off in (0.0, 2.0):
            ks = int((bar_start + b_off * beat) * SR)
            klen = int(0.16 * SR)
            if ks + klen < n:
                kt = np.linspace(0, 0.16, klen, endpoint=False)
                kf = 48 + 70 * np.exp(-kt * 28)
                kp = 2 * np.pi * np.cumsum(kf) / SR
                perc[ks : ks + klen] += np.sin(kp) * np.exp(-kt * 16) * 0.24
        for step in range(8):
            if step % 2 == 1:
                hs = int((bar_start + step * beat / 2) * SR)
                hlen = int(0.055 * SR)
                if hs + hlen < n:
                    ht = np.linspace(0, 0.055, hlen, endpoint=False)
                    shaker = bandpass(rng.normal(0, 1, hlen), 4500, 9500, 2) * np.exp(-ht * 55)
                    perc[hs : hs + hlen] += shaker * 0.06

    mix = lowpass(pad, 2400) + lowpass(pluck, 5200) + lowpass(bass, 360) + perc
    # Smooth fade in/out
    fade_in = np.minimum(t / 0.4, 1.0)
    fade_out = np.minimum((dur - t) / 1.0, 1.0)
    mix = mix * fade_in * fade_out
    normalize_and_save(out_path, mix, peak=0.72)


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sfx_dir = os.path.join(root, "public", "audio", "sfx")
    audio_dir = os.path.join(root, "public", "audio")

    gen_whoosh(os.path.join(sfx_dir, "whoosh.wav"))
    gen_pop(os.path.join(sfx_dir, "pop.wav"))
    gen_confetti(os.path.join(sfx_dir, "confetti.wav"))
    gen_typing(os.path.join(sfx_dir, "typing.wav"))
    gen_alert(os.path.join(sfx_dir, "alert.wav"))
    gen_impact(os.path.join(sfx_dir, "impact.wav"))
    gen_click(os.path.join(sfx_dir, "click.wav"))
    gen_bgm_inspire(os.path.join(audio_dir, "bgm_inspire.wav"))
    print("Generated all SFX and BGM assets successfully.")


if __name__ == "__main__":
    main()
