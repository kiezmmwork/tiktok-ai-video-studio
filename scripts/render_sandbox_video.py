#!/usr/bin/env python3
"""
Pure-Python + Pillow + FFmpeg 9:16 TikTok/Reels/Shorts Renderer for Claude.ai Chat Sandbox.
Zero Node.js, zero npm, zero Chrome, zero internet required!
Renders all 6 modular scene types (TradingView vector UI, real screenshots with spotlight,
and concept cards) + whip-pan transitions + confetti + gold-highlighted Vietnamese subtitles
+ mastered voice + 7 synthesized SFX + BGM directly into a downloadable H.264 MP4.

Usage:
  python3 scripts/render_sandbox_video.py projects/ut-bot-demo.json out/ut-bot.mp4 --auto-voice ban-mai
  python3 scripts/render_sandbox_video.py projects/ut-bot-demo.json out/ut-bot.mp4 --clone-from sample.m4a --save-profile out/my_voice.json
  python3 scripts/render_sandbox_video.py projects/ut-bot-demo.json out/ut-bot.mp4 --voice-profile my_voice.json
  python3 scripts/render_sandbox_video.py projects/ut-bot-demo.json out/ut-bot.mp4 --voice recording.m4a
  python3 scripts/render_sandbox_video.py projects/ut-bot-demo.json out/ut-bot.mp4 --no-voice
"""
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from align_offline_voice import align_project_offline  # noqa: E402
from claude_voice_engine import synth_project_auto  # noqa: E402
from independent_audit import audit_script, audit_video  # noqa: E402
from generate_sfx_and_bgm import (  # noqa: E402
    gen_alert,
    gen_bgm_inspire,
    gen_click,
    gen_confetti,
    gen_impact,
    gen_pop,
    gen_typing,
    gen_whoosh,
)

# Logical design canvas = 1080x1920; rendered at scale S (default 720x1280 for fast sandbox render, or 1080x1920 with --hd)
LOGICAL_W, LOGICAL_H = 1080, 1920

GOLD = (250, 204, 21)
GOLD_DEEP = (245, 158, 11)
RED = (239, 68, 68)
GREEN = (22, 163, 74)
GREEN_TV = (8, 153, 129)
RED_TV = (242, 54, 69)
BLUE = (37, 99, 235)
ORANGE = (249, 115, 22)
WHITE = (255, 255, 255)
INK = (15, 23, 42)
MUTED = (100, 116, 139)
BORDER_LIGHT = (226, 232, 240)


def find_font_file(bold: bool = True) -> Path | None:
    name = "BeVietnamPro-ExtraBold.ttf" if bold else "BeVietnamPro-SemiBold.ttf"
    candidates = [
        ROOT_DIR / "assets" / "fonts" / name,
        SCRIPT_DIR.parent / "assets" / "fonts" / name,
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


class FontCache:
    def __init__(self, scale: float):
        self.scale = scale
        self.bold_path = find_font_file(True)
        self.reg_path = find_font_file(False)
        self._cache: dict[tuple[bool, int], ImageFont.FreeTypeFont] = {}

    def get(self, size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
        px = max(10, int(round(size * self.scale)))
        key = (bold, px)
        if key not in self._cache:
            path = self.bold_path if bold else self.reg_path
            if path and path.exists():
                self._cache[key] = ImageFont.truetype(str(path), px)
            else:
                self._cache[key] = ImageFont.load_default()
        return self._cache[key]


def ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def lerp(a: float, b: float, t: float) -> float:
    t = max(0.0, min(1.0, t))
    return a + (b - a) * t


def make_gradient_bg(w: int, h: int, warning: bool) -> Image.Image:
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    dx = (x - 0.5) * 1.4
    dy = (y - 0.16) * 1.25
    dist = np.clip(np.sqrt(dx * dx + dy * dy), 0.0, 1.0)
    if warning:
        c0 = np.array([62, 13, 24], dtype=np.float32)
        c1 = np.array([8, 10, 18], dtype=np.float32)
    else:
        c0 = np.array([22, 36, 68], dtype=np.float32)
        c1 = np.array([6, 10, 20], dtype=np.float32)
    rgb = c0 * (1.0 - dist[..., None]) + c1 * dist[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")


def generate_candles(count: int, seed: int, base_price: float, noisy: bool) -> list[dict]:
    s = seed % 2147483647 or 1
    def rnd():
        nonlocal s
        s = (s * 16807) % 2147483647
        return (s - 1) / 2147483646.0

    candles = []
    price = float(base_price)
    trend = 0.0
    for i in range(count):
        if i % 7 == 0:
            trend = (rnd() - 0.48) * 4.5
        delta = trend + (rnd() - 0.5) * 9.5
        o = price
        c = o + delta
        hi = max(o, c) + rnd() * 5.2 + 0.8
        lo = min(o, c) - rnd() * 5.2 - 0.8
        candles.append({"o": o, "c": c, "h": hi, "l": lo, "sig": None})
        price = c

    side = "Sell"
    if noisy:
        for i in range(2, count - 2):
            if i % 3 == 0 or (i % 5 == 1 and rnd() > 0.35):
                side = "Buy" if side == "Sell" else "Sell"
                candles[i]["sig"] = side
    else:
        for i in range(4, count - 4, 6):
            best = i
            for j in range(i - 2, i + 3):
                if side == "Sell" and candles[j]["l"] < candles[best]["l"]:
                    best = j
                if side == "Buy" and candles[j]["h"] > candles[best]["h"]:
                    best = j
            side = "Buy" if side == "Sell" else "Sell"
            candles[best]["sig"] = side
    return candles


def draw_tv_toolbar(
    draw: ImageDraw.ImageDraw,
    w: int,
    bar_h: int,
    S: float,
    fonts: FontCache,
    symbol: str,
    timeframe: str,
    save_mode: bool = False,
    hl_indicators: bool = False,
    hl_save: bool = False,
):
    draw.rectangle([0, 0, w, bar_h], fill=WHITE)
    draw.line([0, bar_h - 1, w, bar_h - 1], fill=BORDER_LIGHT, width=max(1, int(2 * S)))
    f_b = fonts.get(23, True)
    f_s = fonts.get(17, False)

    if save_mode:
        bx0, by0, bx1, by1 = int(16 * S), int(8 * S), int(210 * S), bar_h - int(8 * S)
        if hl_save:
            draw.rounded_rectangle([bx0, by0, bx1, by1], radius=int(12 * S), fill=(254, 243, 199), outline=GOLD_DEEP, width=max(2, int(4 * S)))
        draw.text((int(28 * S), int(14 * S)), "Unnamed", font=f_b, fill=INK)
        draw.text((int(28 * S), int(44 * S)), "Save", font=f_s, fill=BLUE)
        draw.text((int(240 * S), int(26 * S)), "○  ⚙  ☁", font=fonts.get(26, False), fill=MUTED)
        draw.text((w - int(250 * S), int(26 * S)), "Trade", font=f_b, fill=INK)
        draw.rounded_rectangle([w - int(156 * S), int(16 * S), w - int(18 * S), bar_h - int(16 * S)], radius=int(24 * S), fill=INK)
        draw.text((w - int(134 * S), int(26 * S)), "Upgrade", font=fonts.get(20, True), fill=WHITE)
    else:
        # Menu + badge 2 + symbol + timeframe
        for ly in (28, 39, 50):
            draw.line([int(22 * S), int(ly * S), int(46 * S), int(ly * S)], fill=INK, width=max(2, int(3 * S)))
        draw.ellipse([int(40 * S), int(14 * S), int(62 * S), int(36 * S)], fill=RED)
        draw.text((int(46 * S), int(15 * S)), "2", font=fonts.get(15, True), fill=WHITE)
        draw.text((int(78 * S), int(26 * S)), f"{symbol}   +   {timeframe}", font=f_b, fill=INK)

        # Indicators button right
        ix0, iy0, ix1, iy1 = w - int(198 * S), int(10 * S), w - int(14 * S), bar_h - int(10 * S)
        if hl_indicators:
            draw.rounded_rectangle([ix0, iy0, ix1, iy1], radius=int(12 * S), fill=(254, 243, 199), outline=GOLD_DEEP, width=max(2, int(4 * S)))
        draw.text((ix0 + int(18 * S), int(26 * S)), "fx Indicators", font=fonts.get(22, True), fill=INK)


def draw_candlesticks(
    img: Image.Image,
    candles: list[dict],
    pan_px: float,
    top_y: int,
    S: float,
    fonts: FontCache,
    show_signals: bool,
    left_pad: int = 0,
):
    draw = ImageDraw.Draw(img)
    w, h = img.size
    chart_w = w - int(124 * S)
    chart_bot = h - int(60 * S)
    chart_h = chart_bot - top_y

    min_p = min(c["l"] for c in candles)
    max_p = max(c["h"] for c in candles)
    pad = (max_p - min_p) * 0.14 or 10.0
    min_p -= pad
    max_p += pad

    def to_y(p: float) -> int:
        return int(top_y + 24 * S + ((max_p - p) / (max_p - min_p)) * (chart_h - 48 * S))

    f_axis = fonts.get(18, False)
    f_sig = fonts.get(15, True)

    # Gridlines & right price axis
    for r in range(8):
        y = int(top_y + 34 * S + (r / 7.0) * (chart_h - 68 * S))
        draw.line([left_pad, y, chart_w, y], fill=(241, 245, 249), width=1)
        pval = max_p - (r / 7.0) * (max_p - min_p)
        draw.text((chart_w + int(10 * S), y - int(10 * S)), f"{pval:,.3f}", font=f_axis, fill=MUTED)

    times = ["07:00", "08:00", "09:00", "10:00", "11:00", "12:00", "13:00", "14:00"]
    for idx, tm in enumerate(times):
        x = int(left_pad + (42 + idx * 102 - (pan_px % 102)) * S)
        if left_pad <= x <= chart_w:
            draw.line([x, top_y, x, chart_bot], fill=(241, 245, 249), width=1)
            draw.text((x - int(22 * S), chart_bot + int(14 * S)), tm, font=f_axis, fill=MUTED)

    draw.line([chart_w, top_y, chart_w, chart_bot], fill=BORDER_LIGHT, width=max(1, int(2 * S)))
    draw.line([left_pad, chart_bot, w, chart_bot], fill=BORDER_LIGHT, width=max(1, int(2 * S)))

    spacing = 22.0 * S
    for idx, c in enumerate(candles):
        x = int(left_pad + 18 * S + idx * spacing - pan_px * S)
        if x < left_pad + int(8 * S) or x > chart_w - int(8 * S):
            continue
        up = c["c"] >= c["o"]
        col = GREEN_TV if up else RED_TV
        y_hi, y_lo = to_y(c["h"]), to_y(c["l"])
        y_top, y_bot = to_y(max(c["o"], c["c"])), to_y(min(c["o"], c["c"]))
        if y_bot - y_top < max(3, int(4 * S)):
            y_bot = y_top + max(3, int(4 * S))
        draw.line([x, y_hi, x, y_lo], fill=col, width=max(1, int(2.4 * S)))
        bw = max(3, int(6.5 * S))
        draw.rectangle([x - bw, y_top, x + bw, y_bot], fill=col)

        if show_signals and c["sig"] == "Sell":
            ry = max(top_y + int(6 * S), y_hi - int(34 * S))
            draw.rounded_rectangle([x - int(26 * S), ry, x + int(26 * S), ry + int(26 * S)], radius=int(6 * S), fill=RED)
            draw.text((x - int(15 * S), ry + int(4 * S)), "Sell", font=f_sig, fill=WHITE)
        elif show_signals and c["sig"] == "Buy":
            ry = min(chart_bot - int(32 * S), y_lo + int(8 * S))
            draw.rounded_rectangle([x - int(26 * S), ry, x + int(26 * S), ry + int(26 * S)], radius=int(6 * S), fill=GREEN)
            draw.text((x - int(15 * S), ry + int(4 * S)), "Buy", font=f_sig, fill=WHITE)

    # Live price pill
    last = candles[min(len(candles) - 1, 34)]
    ly = to_y(last["c"])
    lcol = GREEN_TV if last["c"] >= last["o"] else RED_TV
    draw.rounded_rectangle([chart_w, ly - int(22 * S), w - int(2 * S), ly + int(24 * S)], radius=int(4 * S), fill=lcol)
    draw.text((chart_w + int(8 * S), ly - int(18 * S)), f"{last['c']:,.3f}", font=fonts.get(17, True), fill=WHITE)
    draw.text((chart_w + int(8 * S), ly + int(3 * S)), "01:12", font=fonts.get(14, False), fill=(235, 245, 240))


def render_phone_screen(
    scene: dict,
    local_sec: float,
    pw: int,
    ph: int,
    S: float,
    fonts: FontCache,
    candle_cache: dict,
    screenshot_cache: dict,
    project_root: Path,
) -> Image.Image:
    vis = scene["visual"]
    kind = vis["kind"]
    screen = Image.new("RGBA", (pw, ph), (255, 255, 255, 255))
    draw = ImageDraw.Draw(screen)
    bar_h = int(82 * S)

    if kind == "tv_chart_pan":
        key = (scene["id"], vis.get("seed", 42), vis.get("basePrice", 3605), vis.get("noisySignals", False))
        if key not in candle_cache:
            candle_cache[key] = generate_candles(80, vis.get("seed", 42), vis.get("basePrice", 3605), vis.get("noisySignals", False))
        candles = candle_cache[key]
        zt = vis.get("zoomTarget")
        save_mode = bool(zt and zt.get("area") == "save_layout")
        zoom_scale = 1.0
        origin = (0.5, 0.5)
        hl_ind = False
        hl_save = False
        dim_alpha = 0

        if zt and zt.get("area") not in (None, "none"):
            start_s = float(zt.get("startAtSec", 2.5))
            zp = ease_out_cubic((local_sec - start_s) / 0.45) if local_sec >= start_s else 0.0
            zoom_scale = lerp(1.0, float(zt.get("scale", 1.6)), zp)
            if zt["area"] == "indicators_btn":
                origin = (0.96, 0.02)
                hl_ind = local_sec >= start_s
            elif zt["area"] == "save_layout":
                origin = (0.02, 0.02)
                hl_save = local_sec >= start_s
                dim_alpha = int(115 * zp)

        left_pad = int(62 * S) if vis.get("showLeftToolbar") else 0
        draw_candlesticks(screen, candles, local_sec * 70.0 * float(vis.get("panSpeed", 1.0)), bar_h, S, fonts, vis.get("showSignals", True), left_pad=left_pad)
        if left_pad > 0:
            draw.rectangle([0, bar_h, left_pad, ph], fill=WHITE)
            draw.line([left_pad, bar_h, left_pad, ph], fill=BORDER_LIGHT, width=max(1, int(2 * S)))
            for idx_ic, sym in enumerate(["+", "/", "≈", "T", "⚑", "✎"]):
                draw.text((int(20 * S), bar_h + int((26 + idx_ic * 66) * S)), sym, font=fonts.get(26, True), fill=MUTED)
        if vis.get("showPriceHeader"):
            bp = float(vis.get("basePrice", 3602.68))
            draw.text((left_pad + int(18 * S), bar_h + int(16 * S)), vis.get("symbolTitle", "Gold Spot / U.S. Dollar"), font=fonts.get(21, True), fill=INK)
            draw.rounded_rectangle([left_pad + int(18 * S), bar_h + int(50 * S), left_pad + int(146 * S), bar_h + int(102 * S)], radius=int(8 * S), fill=WHITE, outline=RED, width=max(1, int(2 * S)))
            draw.text((left_pad + int(28 * S), bar_h + int(55 * S)), f"{bp:,.3f}", font=fonts.get(17, True), fill=RED)
            draw.text((left_pad + int(28 * S), bar_h + int(78 * S)), "SELL", font=fonts.get(13, True), fill=RED)
            draw.rounded_rectangle([left_pad + int(164 * S), bar_h + int(50 * S), left_pad + int(292 * S), bar_h + int(102 * S)], radius=int(8 * S), fill=WHITE, outline=BLUE, width=max(1, int(2 * S)))
            draw.text((left_pad + int(174 * S), bar_h + int(55 * S)), f"{bp + 0.13:,.3f}", font=fonts.get(17, True), fill=BLUE)
            draw.text((left_pad + int(174 * S), bar_h + int(78 * S)), "BUY", font=fonts.get(13, True), fill=BLUE)

        if dim_alpha > 0:
            ov = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            ImageDraw.Draw(ov).rectangle([0, bar_h, pw, ph], fill=(8, 12, 24, dim_alpha))
            screen = Image.alpha_composite(screen, ov)
            draw = ImageDraw.Draw(screen)

        draw_tv_toolbar(draw, pw, bar_h, S, fonts, vis.get("symbol", "XAUUSD"), vis.get("timeframe", "5m"), save_mode=save_mode, hl_indicators=hl_ind, hl_save=hl_save)

        if zoom_scale > 1.01:
            crop_w = int(pw / zoom_scale)
            crop_h = int(ph / zoom_scale)
            cx = int(origin[0] * (pw - crop_w))
            cy = int(origin[1] * (ph - crop_h))
            screen = screen.crop((cx, cy, cx + crop_w, cy + crop_h)).resize((pw, ph), Image.Resampling.BILINEAR)

        imp = vis.get("impactAtSec")
        if imp is not None:
            dt = local_sec - float(imp)
            if 0.0 <= dt <= 0.34:
                a = int(175 * (1.0 - abs(dt - 0.06) / 0.28))
                if a > 0:
                    flash = Image.new("RGBA", (pw, ph), (255, 255, 255, min(180, a)))
                    screen = Image.alpha_composite(screen, flash)

    elif kind == "tv_indicator_search":
        draw.text((int(34 * S), int(42 * S)), "Indicators, metrics, and strategies", font=fonts.get(31, True), fill=INK)
        draw.text((pw - int(66 * S), int(38 * S)), "✕", font=fonts.get(32, False), fill=MUTED)
        q = vis.get("query", "UT Bot")
        t0 = float(vis.get("typingStartSec", 0.25))
        td = max(0.3, float(vis.get("typingDurationSec", 1.0)))
        prog = max(0.0, min(1.0, (local_sec - t0) / td))
        typed = q[: int(round(prog * len(q)))]
        caret = "|" if int(local_sec * 3.0) % 2 == 0 and typed else ""
        bx0, by0, bx1, by1 = int(34 * S), int(112 * S), pw - int(34 * S), int(186 * S)
        draw.rounded_rectangle([bx0, by0, bx1, by1], radius=int(18 * S), fill=(248, 250, 252), outline=BLUE if typed else BORDER_LIGHT, width=max(2, int(3 * S)))
        draw.text((bx0 + int(24 * S), by0 + int(20 * S)), f"🔍  {typed or 'Search'}{caret}", font=fonts.get(28, False), fill=INK if typed else MUTED)

        sections = [
            ("PERSONAL", ["Purchased"]),
            ("BUILT-IN", ["Technicals", "Fundamentals"]),
            ("COMMUNITY", ["Editors' picks", "Top", "Trending", "Marketplace"]),
        ]
        cy = int(235 * S)
        for header, rows in sections:
            draw.text((int(38 * S), cy), header, font=fonts.get(19, True), fill=MUTED)
            cy += int(42 * S)
            for row in rows:
                draw.text((int(54 * S), cy), row, font=fonts.get(29, False), fill=INK)
                draw.text((pw - int(62 * S), cy), "›", font=fonts.get(32, False), fill=MUTED)
                cy += int(68 * S)
            cy += int(24 * S)

    elif kind == "tv_search_results":
        q = vis.get("query", "UT Bot")
        items = vis.get("items", [])
        mode = vis.get("mode", "multi_alert")
        alert_rows = set(vis.get("alertRows", [0, 1, 2]))
        target_row = int(vis.get("targetRow", 0))

        draw.text((int(30 * S), int(34 * S)), "‹  Search", font=fonts.get(32, True), fill=INK)
        draw.text((pw - int(62 * S), int(34 * S)), "✕", font=fonts.get(30, False), fill=MUTED)
        draw.rounded_rectangle([int(28 * S), int(102 * S), pw - int(28 * S), int(170 * S)], radius=int(16 * S), fill=WHITE, outline=INK, width=max(2, int(2.5 * S)))
        draw.text((int(52 * S), int(118 * S)), f"🔍  {q}", font=fonts.get(27, False), fill=INK)
        draw.text((int(36 * S), int(200 * S)), "COMMUNITY", font=fonts.get(19, True), fill=MUTED)

        row_h = int(76 * S)
        y0 = int(238 * S)

        def draw_row(idx: int, item: dict, is_target: bool = False):
            ry = y0 + idx * row_h
            if is_target:
                draw.rounded_rectangle([int(20 * S), ry - int(4 * S), pw - int(20 * S), ry + row_h - int(6 * S)], radius=int(14 * S), fill=WHITE)
            if mode == "multi_alert" and idx in alert_rows:
                order = sorted(alert_rows).index(idx)
                if local_sec >= 0.30 + order * 0.22:
                    draw.rounded_rectangle([int(20 * S), ry - int(2 * S), pw - int(20 * S), ry + row_h - int(8 * S)], radius=int(14 * S), fill=(254, 242, 242), outline=RED, width=max(2, int(4.5 * S)))
            draw.text((int(36 * S), ry + int(18 * S)), f"☆  {item['name'][:26]}", font=fonts.get(24, bool(item.get("featured"))), fill=INK)
            auth = item.get("author", "")
            ax = pw - int(260 * S)
            if is_target:
                draw.rounded_rectangle([ax - int(14 * S), ry + int(8 * S), pw - int(36 * S), ry + row_h - int(16 * S)], radius=int(10 * S), fill=(220, 252, 231), outline=GREEN, width=max(2, int(5 * S)))
                draw.text((ax, ry + int(18 * S)), auth[:16], font=fonts.get(23, True), fill=(21, 128, 61))
            else:
                draw.text((ax, ry + int(18 * S)), auth[:16], font=fonts.get(22, False), fill=BLUE)

        for idx, item in enumerate(items[:11]):
            if mode == "spotlight_pick" and idx == target_row:
                continue
            draw_row(idx, item, False)

        if mode == "spotlight_pick" and target_row < len(items):
            dim_p = ease_out_cubic(local_sec / 0.35)
            ov = Image.new("RGBA", (pw, ph), (8, 12, 24, int(180 * dim_p)))
            screen = Image.alpha_composite(screen, ov)
            draw = ImageDraw.Draw(screen)
            draw_row(target_row, items[target_row], True)

    elif kind == "tv_indicator_settings":
        key = (scene["id"], vis.get("seed", 52), 3606, False)
        if key not in candle_cache:
            candle_cache[key] = generate_candles(60, vis.get("seed", 52), 3606, False)
        draw_candlesticks(screen, candle_cache[key], local_sec * 35.0, bar_h, S, fonts, True)
        draw_tv_toolbar(draw, pw, bar_h, S, fonts, vis.get("symbol", "XAUUSD"), "5m")

        show_hl = local_sec >= 0.85
        open_s = float(vis.get("openModalAtSec", 2.2))
        show_modal = local_sec >= open_s

        if show_hl or show_modal:
            ov = Image.new("RGBA", (pw, ph), (8, 12, 24, 145 if show_modal else 110))
            screen = Image.alpha_composite(screen, ov)
            draw = ImageDraw.Draw(screen)

        # Highlighted indicator legend row
        lx0, ly0, lx1, ly1 = int(20 * S), bar_h + int(68 * S), int(460 * S), bar_h + int(118 * S)
        draw.rounded_rectangle([lx0, ly0, lx1, ly1], radius=int(10 * S), fill=WHITE, outline=ORANGE if show_hl else BORDER_LIGHT, width=max(2, int(4.5 * S)))
        draw.text((lx0 + int(14 * S), ly0 + int(10 * S)), f"{vis.get('indicatorLabel', 'UT Bot Alerts 1 10')}  1.000", font=fonts.get(21, True), fill=INK)

        if show_modal:
            mp = ease_out_back((local_sec - open_s) / 0.35)
            mx0, my0, mx1, my1 = int(46 * S), int(340 * S), pw - int(46 * S), int(830 * S)
            draw.rounded_rectangle([mx0, my0, mx1, my1], radius=int(24 * S), fill=WHITE, outline=BORDER_LIGHT, width=max(1, int(2 * S)))
            draw.text((mx0 + int(30 * S), my0 + int(28 * S)), vis.get("modalTitle", "UT Bot Alerts"), font=fonts.get(30, True), fill=INK)
            draw.text((mx1 - int(58 * S), my0 + int(26 * S)), "✕", font=fonts.get(28, False), fill=MUTED)
            # Tabs
            draw.text((mx0 + int(30 * S), my0 + int(84 * S)), "Inputs", font=fonts.get(23, True), fill=INK)
            draw.text((mx0 + int(134 * S), my0 + int(84 * S)), "Style      Visibility", font=fonts.get(23, False), fill=MUTED)
            draw.line([mx0 + int(30 * S), my0 + int(124 * S), mx1 - int(30 * S), my0 + int(124 * S)], fill=BORDER_LIGHT, width=max(1, int(2 * S)))
            draw.line([mx0 + int(30 * S), my0 + int(124 * S), mx0 + int(106 * S), my0 + int(124 * S)], fill=INK, width=max(2, int(4 * S)))

            fy = my0 + int(152 * S)
            for field in vis.get("fields", [])[:4]:
                if field.get("type") == "checkbox":
                    draw.rounded_rectangle([mx0 + int(30 * S), fy, mx0 + int(56 * S), fy + int(26 * S)], radius=int(5 * S), fill=BLUE if field.get("checked") else WHITE, outline=MUTED, width=max(1, int(2 * S)))
                    draw.text((mx0 + int(70 * S), fy - int(2 * S)), field["label"][:38], font=fonts.get(21, False), fill=INK)
                    fy += int(56 * S)
                else:
                    draw.text((mx0 + int(30 * S), fy + int(10 * S)), field["label"][:34], font=fonts.get(21, False), fill=INK)
                    draw.rounded_rectangle([mx1 - int(165 * S), fy, mx1 - int(30 * S), fy + int(48 * S)], radius=int(10 * S), fill=(248, 250, 252), outline=BORDER_LIGHT, width=max(1, int(2 * S)))
                    draw.text((mx1 - int(146 * S), fy + int(10 * S)), str(field.get("value", "")), font=fonts.get(23, True), fill=INK)
                    fy += int(68 * S)

            # Footer buttons
            draw.text((mx0 + int(30 * S), my1 - int(66 * S)), "Defaults ▾", font=fonts.get(21, False), fill=MUTED)
            draw.rounded_rectangle([mx1 - int(252 * S), my1 - int(78 * S), mx1 - int(134 * S), my1 - int(28 * S)], radius=int(12 * S), fill=WHITE, outline=BORDER_LIGHT, width=max(1, int(2 * S)))
            draw.text((mx1 - int(230 * S), my1 - int(66 * S)), "Cancel", font=fonts.get(22, True), fill=INK)
            draw.rounded_rectangle([mx1 - int(118 * S), my1 - int(78 * S), mx1 - int(30 * S), my1 - int(28 * S)], radius=int(12 * S), fill=INK)
            draw.text((mx1 - int(90 * S), my1 - int(66 * S)), "Ok", font=fonts.get(22, True), fill=WHITE)

    elif kind == "screenshot_spotlight":
        img_rel = vis.get("imageSrc", "")
        if img_rel not in screenshot_cache:
            candidates = [
                Path(img_rel),
                project_root / "public" / img_rel,
                project_root / img_rel,
            ]
            loaded = None
            for c in candidates:
                if c.exists():
                    loaded = Image.open(c).convert("RGBA").resize((pw, ph), Image.Resampling.LANCZOS)
                    break
            screenshot_cache[img_rel] = loaded
        base_img = screenshot_cache[img_rel]
        if base_img:
            screen = base_img.copy()
        else:
            screen = Image.new("RGBA", (pw, ph), (15, 23, 42, 255))
            ImageDraw.Draw(screen).text((int(60 * S), int(400 * S)), f"Screenshot: {img_rel}", font=fonts.get(28, True), fill=WHITE)

        fb = vis.get("focusBox")
        sz = float(vis.get("startZoomSec", 0.6))
        zp = ease_out_cubic((local_sec - sz) / 0.45) if local_sec >= sz else 0.0
        if fb and zp > 0.01:
            fx0 = (fb["xPct"] / 100.0) * pw
            fy0 = (fb["yPct"] / 100.0) * ph
            fx1 = ((fb["xPct"] + fb["wPct"]) / 100.0) * pw
            fy1 = ((fb["yPct"] + fb["hPct"]) / 100.0) * ph

            # Real smooth zoom into focusBox center using zoomScale (DEFECT-07 fix)
            target_zoom = max(1.0, min(1.65, float(vis.get("zoomScale", 1.3))))
            cur_scale = 1.0 + (target_zoom - 1.0) * zp
            if cur_scale > 1.01:
                cx = (fx0 + fx1) / 2.0
                cy = (fy0 + fy1) / 2.0
                cw = pw / cur_scale
                ch = ph / cur_scale
                left = max(0.0, min(pw - cw, cx - cw / 2.0))
                top = max(0.0, min(ph - ch, cy - ch / 2.0))
                cropped = screen.crop((int(left), int(top), int(left + cw), int(top + ch)))
                screen = cropped.resize((pw, ph), Image.Resampling.LANCZOS)
                # Remap focusBox into zoomed coordinates
                fx0 = (fx0 - left) * cur_scale
                fy0 = (fy0 - top) * cur_scale
                fx1 = (fx1 - left) * cur_scale
                fy1 = (fy1 - top) * cur_scale

            ix0, iy0 = max(0, int(fx0)), max(0, int(fy0))
            ix1, iy1 = min(pw, int(fx1)), min(ph, int(fy1))
            ov = Image.new("RGBA", (pw, ph), (6, 10, 20, int(145 * zp)))
            ImageDraw.Draw(ov).rectangle([ix0, iy0, ix1, iy1], fill=(0, 0, 0, 0))
            screen = Image.alpha_composite(screen, ov)
            col_map = {"gold": GOLD, "red": RED, "green": GREEN, "blue": BLUE}
            ImageDraw.Draw(screen).rounded_rectangle(
                [ix0, iy0, ix1, iy1],
                radius=int(16 * S),
                outline=col_map.get(fb.get("color", "gold"), GOLD),
                width=max(2, int(6 * S)),
            )

    elif kind == "concept_cards":
        screen = Image.new("RGBA", (pw, ph), (15, 23, 42, 255))
        draw = ImageDraw.Draw(screen)
        accent_map = {"gold": GOLD, "green": GREEN, "red": RED, "blue": BLUE}
        cy = int(54 * S)
        for idx, card in enumerate(vis.get("cards", [])):
            pop = ease_out_cubic((local_sec - idx * 0.25) / 0.35)
            if pop <= 0.02:
                continue
            off_x = int((1.0 - pop) * 60 * S)
            acc = accent_map.get(card.get("accent", "gold"), GOLD)
            cx0, cy0, cx1, cy1 = int(36 * S) + off_x, cy, pw - int(36 * S) + off_x, cy + int(172 * S)
            draw.rounded_rectangle([cx0, cy0, cx1, cy1], radius=int(24 * S), fill=(30, 41, 59, 255), outline=(51, 65, 85, 255), width=max(1, int(2 * S)))
            draw.rounded_rectangle([cx0, cy0, cx0 + int(12 * S), cy1], radius=int(6 * S), fill=acc)

            # High-contrast blended dark-tinted icon square + centered bright icon label (DEFECT-03 fix)
            bx0, by0 = cx0 + int(28 * S), cy0 + int(44 * S)
            bx1, by1 = cx0 + int(110 * S), cy0 + int(126 * S)
            bg_tint = (
                int(30 * 0.78 + acc[0] * 0.22),
                int(41 * 0.78 + acc[1] * 0.22),
                int(59 * 0.78 + acc[2] * 0.22),
                255,
            )
            draw.rounded_rectangle([bx0, by0, bx1, by1], radius=int(18 * S), fill=bg_tint, outline=acc, width=max(2, int(2.5 * S)))
            icon_txt = str(card.get("icon", "✦"))[:3]
            f_ico = fonts.get(28 if len(icon_txt) >= 3 else 34, True)
            ib = draw.textbbox((0, 0), icon_txt, font=f_ico)
            iw, ih = ib[2] - ib[0], ib[3] - ib[1]
            draw.text(((bx0 + bx1 - iw) / 2.0, (by0 + by1 - ih) / 2.0 - int(3 * S)), icon_txt, font=f_ico, fill=WHITE)

            draw.text((cx0 + int(130 * S), cy0 + int(34 * S)), card.get("title", "")[:34], font=fonts.get(30, True), fill=WHITE)
            if card.get("subtitle"):
                draw.text((cx0 + int(130 * S), cy0 + int(90 * S)), card["subtitle"][:44], font=fonts.get(23, False), fill=(203, 213, 225))
            cy += int(198 * S)

    return screen


def draw_confetti(draw: ImageDraw.ImageDraw, elapsed: float, origin_y: float, S: float):
    if elapsed < 0 or elapsed > 1.8:
        return
    palette = [GOLD, GREEN, (56, 189, 248), ORANGE, (236, 72, 153), (168, 85, 247)]
    t = elapsed * 30.0
    for i in range(34):
        ang = math.radians((i * 137.5) % 360)
        spd = 10 + ((i * 29) % 18)
        x = (540 + math.cos(ang) * spd * 1.15 * t) * S
        y = (origin_y + (math.sin(ang) * spd * 0.9 - 10) * t + 0.42 * t * t) * S
        w = (16 + (i % 3) * 8) * S
        h = (10 + (i % 2) * 8) * S
        draw.rectangle([x, y, x + w, y + h], fill=palette[i % len(palette)])


def draw_centered_text(draw: ImageDraw.ImageDraw, text: str, center_x: float, y: float, font: ImageFont.FreeTypeFont, fill: tuple):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text((center_x - tw / 2.0, y), text, font=font, fill=fill)


def fit_subtitle_font(
    draw: ImageDraw.ImageDraw,
    parts: list[str],
    max_inner_w: int,
    fonts: FontCache,
    start_size: int = 46,
    min_size: int = 22,
) -> tuple[ImageFont.FreeTypeFont, list[tuple[str, int]], int]:
    """Auto-shrink subtitle font size so even long 6-word bilingual chunks fit cleanly inside the pill."""
    for sz in range(start_size, min_size - 1, -2):
        f = fonts.get(sz, True)
        widths = []
        tot = 0
        for p in parts:
            if not p:
                continue
            bb = draw.textbbox((0, 0), p, font=f)
            pw = bb[2] - bb[0]
            widths.append((p, pw))
            tot += pw
        if tot <= max_inner_w or sz == min_size:
            return f, widths, tot
    return fonts.get(min_size, True), [], 0


def draw_highlighted_subtitle(
    canvas: Image.Image,
    chunk: dict,
    W: int,
    H: int,
    S: float,
    fonts: FontCache,
):
    text = chunk["text"]
    kws = sorted([k for k in chunk.get("highlightWords", []) if k], key=len, reverse=True)
    if kws:
        pat = "(" + "|".join(re.escape(k) for k in kws) + ")"
        parts = re.split(pat, text, flags=re.IGNORECASE)
    else:
        parts = [text]

    pad_x = int(34 * S)
    max_box_w = int(940 * S)
    max_inner_w = max_box_w - pad_x * 2
    tmp_draw = ImageDraw.Draw(canvas)
    font, raw_segs, total_w = fit_subtitle_font(tmp_draw, parts, max_inner_w, fonts, start_size=46, min_size=22)
    seg_info = [
        (p, pw, GOLD if any(p.lower() == k.lower() for k in kws) else WHITE)
        for p, pw in raw_segs
    ]

    box_w = min(max_box_w, total_w + pad_x * 2)
    box_h = int(96 * S)
    bx0 = (W - box_w) // 2
    by0 = H - int(520 * S)

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle([bx0, by0, bx0 + box_w, by0 + box_h], radius=int(22 * S), fill=(13, 19, 34, 236), outline=(255, 255, 255, 32), width=max(1, int(2 * S)))
    bb_h = od.textbbox((0, 0), text, font=font)
    th = bb_h[3] - bb_h[1]
    cx = (W - total_w) / 2.0
    ty = by0 + (box_h - th) / 2.0 - int(4 * S)
    for p, pw, col in seg_info:
        od.text((cx, ty), p, font=font, fill=col)
        cx += pw
    canvas.alpha_composite(ov)


def build_mixed_audio_wav(project: dict, total_frames: int, fps: int, sfx_dir: Path, bgm_path: Path, out_wav: Path):
    sr = 44100
    total_samples = int(round((total_frames / fps) * sr)) + sr // 2
    mix = np.zeros((total_samples, 2), dtype=np.float32)

    def read_stereo(p: Path) -> np.ndarray:
        r, data = wavfile.read(str(p))
        if data.dtype == np.int16:
            arr = data.astype(np.float32) / 32768.0
        else:
            arr = data.astype(np.float32)
        if arr.ndim == 1:
            arr = np.stack([arr, arr], axis=1)
        if r != sr:
            # Simple linear resample if needed
            new_len = int(round(len(arr) * sr / r))
            x_old = np.linspace(0, 1, len(arr))
            x_new = np.linspace(0, 1, new_len)
            arr = np.stack([np.interp(x_new, x_old, arr[:, 0]), np.interp(x_new, x_old, arr[:, 1])], axis=1)
        return arr

    # 1. Looped BGM with fade-out
    bgm_vol = float(project.get("bgm", {}).get("volume", 0.14))
    if bgm_path.exists() and bgm_vol > 0:
        bgm = read_stereo(bgm_path)
        reps = (total_samples // len(bgm)) + 2
        tiled = np.tile(bgm, (reps, 1))[:total_samples]
        fade_len = min(sr, total_samples // 4)
        tiled[-fade_len:] *= np.linspace(1.0, 0.05, fade_len)[:, None]
        mix += tiled * bgm_vol

    # 2. Per-scene Voice + SFX cues
    frame_cursor = 0
    for sc in project.get("scenes", []):
        dur_frames = max(15, int(round((sc.get("durationMs", 3500) / 1000.0) * fps)))
        start_sample = int(round((frame_cursor / fps) * sr))

        af = sc.get("audioFile")
        if af and Path(af).exists():
            v = read_stereo(Path(af))
            end_s = min(total_samples, start_sample + len(v))
            mix[start_sample:end_s] += v[: end_s - start_sample] * 1.0

        for cue in sc.get("sfx", []):
            sf_p = sfx_dir / f"{cue['type']}.wav"
            if not sf_p.exists():
                continue
            s_arr = read_stereo(sf_p)
            c_start = start_sample + int(round(float(cue.get("atSec", 0.0)) * sr))
            if c_start >= total_samples:
                continue
            c_end = min(total_samples, c_start + len(s_arr))
            mix[c_start:c_end] += s_arr[: c_end - c_start] * float(cue.get("volume", 0.7))

        frame_cursor += dur_frames

    # Soft limiter & save 16-bit WAV
    peak = float(np.max(np.abs(mix)))
    if peak > 0.96:
        mix = mix / peak * 0.94
    wavfile.write(str(out_wav), sr, np.int16(np.clip(mix, -1.0, 1.0) * 32767))


def ensure_sfx_assets(audio_root: Path) -> tuple[Path, Path]:
    sfx_dir = audio_root / "sfx"
    bgm_path = audio_root / "bgm_inspire.wav"
    sfx_dir.mkdir(parents=True, exist_ok=True)
    gens = {
        "whoosh.wav": gen_whoosh,
        "pop.wav": gen_pop,
        "confetti.wav": gen_confetti,
        "typing.wav": gen_typing,
        "alert.wav": gen_alert,
        "impact.wav": gen_impact,
        "click.wav": gen_click,
    }
    for fname, fn in gens.items():
        p = sfx_dir / fname
        if not p.exists():
            fn(str(p))
    if not bgm_path.exists():
        gen_bgm_inspire(str(bgm_path))
    return sfx_dir, bgm_path


def render_video(
    project_json: Path,
    out_mp4: Path,
    voice_file: Path | None = None,
    no_voice: bool = False,
    hd: bool = False,
    fps: int = 24,
    auto_voice: str | None = None,
    voice_profile: Path | None = None,
    clone_from: Path | None = None,
    save_profile: Path | None = None,
    api_key: str | None = None,
    speed: float = 1.06,
    auto_audit: bool = True,
):
    safe_stem = (
        re.sub(r"[^a-zA-Z0-9_-]+", "_", out_mp4.stem).strip("_")
        or re.sub(r"[^a-zA-Z0-9_-]+", "_", project_json.stem).strip("_")
        or "render"
    )
    work_dir = out_mp4.parent / f".work_{safe_stem}"
    work_dir.mkdir(parents=True, exist_ok=True)
    review_dir = out_mp4.parent / "review"
    review_dir.mkdir(parents=True, exist_ok=True)
    active_json = work_dir / "active-project.json"
    scene_audio_dir = work_dir / "scene_audio"

    if auto_audit:
        print("==> [AUTO GATE 1] Running Independent Script & Anti-AI-Slop Audit before synthesis...")
        rc1, rep1 = audit_script(project_json, review_dir)
        if rc1 != 0:
            raise RuntimeError(
                f"GATE 1 BLOCKED ({rep1['verdict']} | {rep1['score']}/100): "
                f"{'; '.join(rep1.get('blockingDefects', ['Score < 85']))}. "
                "Hãy sửa các lỗi trên trước khi lồng tiếng & render!"
            )

    per_scene_audio = None
    voice_provider = None

    # Auto-synthesize voice directly inside Claude Chat if requested (or when no --voice/--no-voice given)
    if not no_voice and voice_file is None and (auto_voice or voice_profile or clone_from):
        synth_res = synth_project_auto(
            project_json,
            scene_audio_dir,
            voice_id=auto_voice,
            speed=speed,
            api_key=api_key,
            voice_profile=voice_profile,
            clone_from=clone_from,
            save_profile=save_profile,
        )
        voice_provider = synth_res.get("provider")
        if synth_res.get("mode") == "per_scene":
            per_scene_audio = synth_res["files"]
        elif synth_res.get("mode") == "single_batch":
            voice_file = Path(synth_res["batch_wav"])

    project = align_project_offline(
        project_json,
        active_json,
        scene_audio_dir,
        voice_file=voice_file,
        no_voice=no_voice,
        per_scene_audio=per_scene_audio,
        voice_provider=voice_provider,
    )

    sfx_dir, bgm_path = ensure_sfx_assets(work_dir / "assets_audio")

    W, H = (1080, 1920) if hd else (720, 1280)
    S = W / float(LOGICAL_W)
    fonts = FontCache(S)

    bg_navy = make_gradient_bg(W, H, warning=False)
    bg_warn = make_gradient_bg(W, H, warning=True)

    # Pre-schedule scenes
    scenes = project["scenes"]
    sched = []
    f_cursor = 0
    for sc in scenes:
        df = max(15, int(round((sc["durationMs"] / 1000.0) * fps)))
        sched.append((sc, f_cursor, df))
        f_cursor += df
    total_frames = f_cursor

    mixed_wav = work_dir / "mixed_audio.wav"
    print(f"==> Mixing audio (voice + 7 SFX + BGM) for {total_frames / fps:.2f}s...")
    build_mixed_audio_wav(project, total_frames, fps, sfx_dir, bgm_path, mixed_wav)

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
        "-i", str(mixed_wav),
        "-c:v", "libx264", "-preset", "fast", "-crf", "22", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
        str(out_mp4),
    ]

    print(f"==> Rendering {total_frames} frames ({W}x{H} @ {fps}fps) offline via Pillow + FFmpeg...")
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    candle_cache: dict = {}
    screenshot_cache: dict = {}
    pw, ph = int(856 * S), int(1328 * S)

    for sc, _, df in sched:
        mood_bg = bg_warn if sc.get("mood") == "warning" else bg_navy
        trans_in = sc.get("transitionIn", "whip_left")

        for lf in range(df):
            local_sec = lf / float(fps)
            canvas = mood_bg.copy().convert("RGBA")
            draw = ImageDraw.Draw(canvas)

            # Whip-pan offset
            tx = 0
            if trans_in == "whip_left" and lf < 5:
                tx = int((1.0 - ease_out_cubic(lf / 5.0)) * 160 * S)

            # Optional impact shake
            sx, sy = 0, 0
            if sc["visual"]["kind"] == "tv_chart_pan" and sc["visual"].get("impactAtSec") is not None:
                dt = local_sec - float(sc["visual"]["impactAtSec"])
                if 0.0 <= dt <= 0.35:
                    decay = 1.0 - dt / 0.35
                    sx = int(math.sin(dt * 95.0) * 16 * S * decay)
                    sy = int(math.cos(dt * 115.0) * 10 * S * decay)

            # Header badge + title
            header_y = int(126 * S)
            if sc.get("stepBadge"):
                bv = sc.get("stepBadgeVariant", "gold")
                bg_c = RED if bv == "red" else GREEN if bv == "green" else BLUE if bv == "blue" else GOLD
                fg_c = INK if bv == "gold" else WHITE
                fb = fonts.get(28, True)
                bt = sc["stepBadge"].upper()
                bb = draw.textbbox((0, 0), bt, font=fb)
                bw = (bb[2] - bb[0]) + int(56 * S)
                bh = int(50 * S)
                bx0 = (W - bw) // 2 + tx
                draw.rounded_rectangle([bx0, header_y, bx0 + bw, header_y + bh], radius=bh // 2, fill=bg_c)
                draw_centered_text(draw, bt, W / 2.0 + tx, header_y + int(7 * S), fb, fg_c)
                header_y += bh + int(16 * S)

            ft = fonts.get(62, True)
            for ti, line in enumerate(sc.get("titleLines", [])):
                col = GOLD if (sc.get("hookTitleStyle") and ti == 0) else WHITE
                draw_centered_text(draw, line.upper(), W / 2.0 + tx, header_y + ti * int(72 * S), ft, col)

            # Phone frame
            px0, py0 = int(96 * S) + tx + sx, int(390 * S) + sy
            px1, py1 = px0 + int(888 * S), py0 + int(1360 * S)
            draw.rounded_rectangle([px0, py0, px1, py1], radius=int(64 * S), fill=INK, outline=(255, 255, 255, 42), width=max(1, int(2 * S)))

            screen_img = render_phone_screen(sc, local_sec, pw, ph, S, fonts, candle_cache, screenshot_cache, project_json.parent.parent)
            # Clip screen into rounded corners
            mask = Image.new("L", (pw, ph), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw, ph], radius=int(50 * S), fill=255)
            canvas.paste(screen_img, (px0 + int(16 * S), py0 + int(16 * S)), mask)
            draw = ImageDraw.Draw(canvas)

            # Callout pill + confetti
            co = sc.get("callout")
            if co and local_sec >= float(co.get("delaySec", 0.35)):
                el = local_sec - float(co.get("delaySec", 0.35))
                dur_lim = co.get("durationSec")
                if dur_lim is None or el <= float(dur_lim):
                    pos_y = 422 if co.get("position") == "top" else 1120 if co.get("position") == "middle" else 1215
                    if co.get("confetti"):
                        draw_confetti(draw, el, pos_y + 28, S)
                    v_map = {"gold": (GOLD, INK), "red": (RED, WHITE), "green": (GREEN, WHITE), "blue": (BLUE, WHITE), "dark": ((15, 23, 42), WHITE)}
                    cbg, cfg = v_map.get(co.get("variant", "gold"), (GOLD, INK))
                    fc = fonts.get(38, True)
                    bb = draw.textbbox((0, 0), co["text"], font=fc)
                    cw = (bb[2] - bb[0]) + int(76 * S)
                    ch = int(76 * S)
                    cx0 = (W - cw) // 2 + tx
                    cy0 = int(pos_y * S)
                    draw.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=int(22 * S), fill=cbg, outline=(255, 255, 255, 90), width=max(1, int(2 * S)))
                    draw_centered_text(draw, co["text"], W / 2.0 + tx, cy0 + int(14 * S), fc, cfg)

            # End card CTA + confetti
            ec = sc.get("endCard")
            if ec and local_sec >= float(ec.get("appearAtSec", 2.8)):
                el = local_sec - float(ec.get("appearAtSec", 2.8))
                if ec.get("confetti"):
                    draw_confetti(draw, el, 1200, S)
                ex0, ey0, ex1, ey1 = int(132 * S) + tx, int(990 * S), W - int(132 * S) + tx, int(1176 * S)
                draw.rounded_rectangle([ex0, ey0, ex1, ey1], radius=int(28 * S), fill=(12, 18, 32, 245), outline=GOLD, width=max(1, int(2 * S)))
                draw_centered_text(draw, ec.get("eyebrow", "VIDEO SAU"), W / 2.0 + tx, ey0 + int(24 * S), fonts.get(28, True), GOLD)
                draw_centered_text(draw, ec.get("title", "").upper(), W / 2.0 + tx, ey0 + int(74 * S), fonts.get(40, True), WHITE)

                cy0, cy1 = ey1 + int(22 * S), ey1 + int(106 * S)
                draw.rounded_rectangle([ex0, cy0, ex1, cy1], radius=int(22 * S), fill=GOLD)
                draw_centered_text(draw, ec.get("ctaText", ""), W / 2.0 + tx, cy0 + int(18 * S), fonts.get(38, True), INK)

            # Compliance disclaimer bar
            if sc.get("disclaimer"):
                dy0, dy1 = H - int(395 * S), H - int(345 * S)
                draw.rounded_rectangle([int(112 * S), dy0, W - int(112 * S), dy1], radius=int(12 * S), fill=(10, 15, 28, 195))
                draw_centered_text(draw, sc["disclaimer"], W / 2.0, dy0 + int(10 * S), fonts.get(23, False), (226, 232, 240))

            # Highlighted Vietnamese subtitle pill
            cur_ms = local_sec * 1000.0
            active_sub = next((s for s in sc.get("subtitles", []) if s["startMs"] <= cur_ms < s["endMs"]), None)
            if active_sub:
                draw_highlighted_subtitle(canvas, active_sub, W, H, S, fonts)

            proc.stdin.write(canvas.convert("RGB").tobytes())

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg exited with code {ret}")
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"✓ Offline MP4 rendered cleanly -> {out_mp4} ({size_mb:.2f} MB | {W}x{H} @ {fps}fps)")

    if auto_audit:
        print("==> [AUTO GATE 2] Running Independent Post-Render MP4, Audio & Visual Contact Sheet Audit...")
        rc2, rep2 = audit_video(active_json, out_mp4, review_dir, no_voice=no_voice)
        if rc2 != 0:
            raise RuntimeError(
                f"GATE 2 BLOCKED ({rep2['verdict']} | {rep2['score']}/100): "
                f"{'; '.join(rep2.get('blockingDefects', ['Score < 85']))}. "
                "Kiểm tra lại audio/contact_sheet trước khi giao video cho user!"
            )


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    args = sys.argv[1:]
    proj_p = Path(args[0]).resolve()
    out_p = Path(args[1]).resolve()
    voice_p = None
    auto_v = None
    prof_p = None
    clone_p = None
    save_prof_p = None
    api_k = os.environ.get("VIENEU_API_KEY")
    spd = 1.06
    no_v = "--no-voice" in args
    hd_flag = "--hd" in args
    auto_aud = "--skip-audit" not in args
    if "--voice" in args:
        voice_p = Path(args[args.index("--voice") + 1]).expanduser().resolve()
    if "--auto-voice" in args:
        auto_v = args[args.index("--auto-voice") + 1]
    if "--voice-profile" in args:
        prof_p = Path(args[args.index("--voice-profile") + 1]).expanduser().resolve()
    if "--clone-from" in args:
        clone_p = Path(args[args.index("--clone-from") + 1]).expanduser().resolve()
    if "--save-profile" in args:
        save_prof_p = Path(args[args.index("--save-profile") + 1]).expanduser().resolve()
    if "--api-key" in args:
        api_k = args[args.index("--api-key") + 1]
    if "--speed" in args:
        spd = float(args[args.index("--speed") + 1])
    # Default to auto-voice (VieNeu v4 Free 48kHz) when no explicit voice mode is specified
    if not no_v and voice_p is None and prof_p is None and clone_p is None and auto_v is None:
        auto_v = "auto"
    render_video(
        proj_p,
        out_p,
        voice_file=voice_p,
        no_voice=no_v,
        hd=hd_flag,
        auto_voice=auto_v,
        voice_profile=prof_p,
        clone_from=clone_p,
        save_profile=save_prof_p,
        api_key=api_k,
        speed=spd,
        auto_audit=auto_aud,
    )
