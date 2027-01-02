#!/usr/bin/env python3
"""
Automated Script QC Gate & 100-Point Viral Rubric Scorer (Stage 0C):
Validates projects/<slug>.json BEFORE voice synthesis or Remotion rendering and scores
it out of 100 across 5 criteria (20 pts each):
  1. Hook & 2s Đầu (0-20)
  2. Nhịp Giữ Chân & Pattern Interrupt (0-20)
  3. Giá Trị Thực Tế & Độ Rõ Ràng (0-20)
  4. CTA & Vòng Lặp Mở Open Loop (0-20)
  5. An Toàn Chính Sách TikTok & Kỹ Thuật TTS (0-20)
Also exports a 1-take recording sheet to research/<slug>_recording_sheet.md.
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
try:
    from build_audio import VI_TTS_PHONETICS  # noqa: E402
except Exception:
    VI_TTS_PHONETICS = {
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

VALID_VISUAL_KINDS = {
    "tv_chart_pan",
    "tv_indicator_search",
    "tv_search_results",
    "tv_indicator_settings",
    "screenshot_spotlight",
    "concept_cards",
}

FINANCE_TRIGGER_TERMS = [
    "vào lệnh", "giao dịch", "trade", "forex", "crypto", "vàng",
    "xauusd", "btcusdt", "chỉ báo", "lợi nhuận", "cháy tài khoản", "đầu tư",
]

RISKY_TIKTOK_CLAIMS = [
    "chắc thắng", "100% thắng", "không bao giờ thua", "x2 tài khoản",
    "x10 tài khoản", "làm giàu nhanh", "bao lãi", "cam kết lợi nhuận",
]

FLUFF_OPENERS = [
    "xin chào các bạn", "chào mừng mọi người", "hello mọi người",
    "hôm nay mình sẽ giới thiệu", "chào các bạn đã quay trở lại",
    "trong video hôm nay", "trong thế giới ngày nay",
]

AI_SLOP_CLICHES = [
    "trong thế giới ngày nay",
    "trong video hôm nay mình sẽ",
    "trong video hôm nay chúng ta sẽ",
    "hãy cùng khám phá",
    "hãy cùng tìm hiểu",
    "không thể phủ nhận",
    "đóng vai trò quan trọng",
    "tối ưu hóa hiệu quả",
    "thay đổi cuộc đời bạn",
    "cực kỳ hiệu quả và mạnh mẽ",
    "đừng bỏ lỡ cơ hội",
    "chúc các bạn thành công",
    "hẹn gặp lại các bạn ở những video tiếp theo",
    "cảm ơn các bạn đã xem hết video",
    "bạn có biết rằng",
    "nhìn chung thì",
    "tóm lại là",
    "một công cụ vô cùng mạnh mẽ",
    "bí mật ít ai biết",
    "vô cùng đơn giản và hiệu quả",
]

HOOK_POWER_WORDS = [
    "miễn phí", "điện thoại", "đừng", "sai lầm", "bí mật", "90%",
    "cháy tài khoản", "tại sao", "người mới", "chỉ trong", "mất tiền",
]

COMMON_OK_ASCII = {
    "ok", "video", "app", "ai", "bot", "buy", "sell", "save", "pro",
    "vip", "top", "hot", "free", "link", "bio", "id", "sl", "tp", "rr",
}


def analyze_anti_slop_and_prosody(scenes: list[dict], full_text: str) -> dict:
    """Measure AI-Slop clichés, sentence burstiness, concrete specifics, and anti-monotone voice cues."""
    low_full = full_text.lower()
    cliche_hits = [c for c in AI_SLOP_CLICHES if c in low_full]

    # Split into spoken clauses/sentences to measure rhythm & burstiness
    sentences = [
        s.strip()
        for s in re.split(r"[.!?…\n]+", full_text)
        if s.strip()
    ]
    sent_lens = [len(s.split()) for s in sentences if s.split()]
    short_punch_count = sum(1 for n in sent_lens if 2 <= n <= 10)
    run_on_clauses = []
    for sc in scenes:
        for clause in re.split(r"[.!?,;—–\n]+", sc.get("narration", "")):
            wc = len(clause.split())
            if wc > 24:
                run_on_clauses.append((sc.get("id", "?"), wc))

    # Concrete specificity: digits, percentages, quoted/UI terms, technical acronyms, CamelCase UI/app names
    concrete_tokens = set(re.findall(r"\b\d+(?:[.,]\d+)?%?\b", full_text))
    concrete_tokens.update(re.findall(r"\b[A-Z]{2,6}\b", full_text))
    concrete_tokens.update(re.findall(r"\b[A-Z][a-z]+[A-Z][A-Za-z0-9]*\b", full_text))
    concrete_tokens.update(re.findall(r"[\"“”'`]([^\"“”'`]{2,28})[\"“”'`]", full_text))

    # Voice prosody / anti-monotone dynamics across scenes
    speeds = set()
    emphasis_scenes = 0
    pause_scenes = 0
    delivery_tones = set()
    for sc in scenes:
        deliv = sc.get("delivery") or {}
        if isinstance(deliv, dict):
            if deliv.get("speed") is not None:
                speeds.add(round(float(deliv["speed"]), 2))
            if deliv.get("tone"):
                delivery_tones.add(str(deliv["tone"]).lower())
            if deliv.get("pauseBeforeMs", 0) >= 120 or deliv.get("pauseAfterMs", 0) >= 220:
                pause_scenes += 1
            if deliv.get("emphasisWords") or deliv.get("cueTag"):
                emphasis_scenes += 1
        if sc.get("emphasisWords"):
            emphasis_scenes += 1
        if sc.get("mood") == "warning" or "—" in sc.get("narration", "") or "..." in sc.get("narration", ""):
            pause_scenes += 1

    has_prosody_variation = (
        len(speeds) >= 2
        or len(delivery_tones) >= 2
        or emphasis_scenes >= 2
        or pause_scenes >= 2
    )

    return {
        "cliche_hits": cliche_hits,
        "sentence_count": len(sent_lens),
        "short_punch_count": short_punch_count,
        "run_on_clauses": run_on_clauses,
        "concrete_count": len(concrete_tokens),
        "speeds": sorted(speeds),
        "delivery_tones": sorted(delivery_tones),
        "emphasis_scenes": emphasis_scenes,
        "pause_scenes": pause_scenes,
        "has_prosody_variation": has_prosody_variation,
    }


def is_likely_english_term(tok: str, is_sentence_start: bool) -> bool:
    low = tok.lower()
    if low in COMMON_OK_ASCII or len(tok) < 2:
        return False
    if tok.isupper() and len(tok) >= 2:
        return True
    if any(c.isupper() for c in tok[1:]):
        return True
    if re.search(r"[fjwz]", low):
        return True
    if re.search(
        r"(sh|ck|oo|ee|tz|str|pl|pr|br|cr|dr|gr|st|sp|sk|xt|rt|rd|nd|ld|nt$|ing$|tion$|ment$|bot$|view$|trade)",
        low,
    ):
        return True
    if not is_sentence_start and tok[0].isupper():
        return True
    return False


def find_unmapped_english_terms(text: str) -> list[str]:
    known_lower = {k.lower() for k in VI_TTS_PHONETICS.keys()}
    unmapped = []
    for m in re.finditer(r"\b[A-Za-z][A-Za-z0-9_-]{1,}\b", text):
        tok = m.group(0)
        prefix = text[: m.start()].rstrip()
        is_start = (not prefix) or prefix.endswith((".", "!", "?", ":", "\n"))
        if not is_likely_english_term(tok, is_start):
            continue
        low = tok.lower()
        if any(low in k.split() or low == k for k in known_lower):
            continue
        if tok not in unmapped:
            unmapped.append(tok)
    return unmapped


def export_recording_sheet(project: dict, out_md: Path):
    out_md.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Phiếu Thu Âm Giọng Thật — {project.get('title', project['id'])}",
        "",
        f"- **Kênh CTA:** `{project.get('channelHandle', '@kenh.ai')}`",
        "- **Hướng dẫn:** Mở app Ghi âm trên điện thoại, đọc **1 lèo liên tục** các câu bên dưới (nghỉ nhẹ ~0.3 giây giữa mỗi câu). Có thể đổi nhẹ từ xưng hô cho tự nhiên, hệ thống `faster-whisper` vẫn tự tách chuẩn từng cảnh.",
        "",
        "---",
        "",
    ]
    total_words = 0
    for idx, sc in enumerate(project.get("scenes", []), 1):
        narr = sc.get("narration", "").strip()
        wc = len(narr.split())
        total_words += wc
        badge = sc.get("stepBadge") or "HOOK"
        title = " ".join(sc.get("titleLines", []))
        lines.append(f"### Câu {idx} — {badge}: {title} ({wc} từ)")
        lines.append(f"> {narr}")
        lines.append("")

    est_sec = round(total_words / 4.2, 1)
    lines.extend(
        [
            "---",
            f"**Tổng cộng:** {total_words} từ (~{est_sec} giây đọc tự nhiên nhịp TikTok).",
            "",
            "**Lệnh ghép giọng thật sau khi thu âm:**",
            "```bash",
            f"bash scripts/produce.sh projects/{project['id']}.json out/{project['id']}_myvoice.mp4 /duong/dan/file_ghi_am.m4a",
            "```",
        ]
    )
    out_md.write_text("\n".join(lines), encoding="utf-8")


def validate_project(json_path: Path, write_sheet: bool = True) -> int:
    project = json.loads(json_path.read_text(encoding="utf-8"))
    errors: list[str] = []
    warnings: list[str] = []

    scenes = project.get("scenes", [])
    if not scenes:
        errors.append("Project has 0 scenes.")
        print("✗ Project has 0 scenes.")
        return 1

    total_words = 0
    full_text_lower = ""
    has_disclaimer = False
    end_card_obj = None
    unmapped_terms: list[str] = []
    long_scenes = 0
    scenes_with_good_hl = 0
    visual_kinds_used = set()
    has_pattern_interrupt = False
    step_badge_count = 0

    for idx, sc in enumerate(scenes, 1):
        sid = sc.get("id", f"scene_{idx}")
        narr = sc.get("narration", "").strip()
        if not narr:
            errors.append(f"[{sid}] Missing narration text.")
            continue
        wc = len(narr.split())
        total_words += wc
        full_text_lower += " " + narr.lower()

        if wc > 36:
            long_scenes += 1
            warnings.append(f"[{sid}] Scene narration is long ({wc} words; recommend <= 32 words).")

        hl = sc.get("highlightWords", [])
        hl_ok = bool(hl)
        if not hl:
            warnings.append(f"[{sid}] No highlightWords configured.")
        for kw in hl:
            if kw.lower() not in narr.lower():
                hl_ok = False
                warnings.append(f"[{sid}] highlightWord '{kw}' not found verbatim in narration.")
        if hl_ok:
            scenes_with_good_hl += 1

        visual = sc.get("visual", {})
        vkind = visual.get("kind")
        if vkind not in VALID_VISUAL_KINDS:
            errors.append(f"[{sid}] Invalid visual.kind='{vkind}'.")
        else:
            visual_kinds_used.add(vkind)

        if vkind == "screenshot_spotlight":
            img = visual.get("imageSrc", "")
            img_exists = any(
                p.exists()
                for p in (
                    Path(img),
                    Path.cwd() / img,
                    json_path.parent / img,
                    ROOT / "public" / img,
                )
            )
            if img and not img_exists:
                warnings.append(f"[{sid}] Screenshot file not yet present at {img} (or public/{img}).")

        if sc.get("stepBadge"):
            step_badge_count += 1
        if sc.get("mood") == "warning" or any(
            c.get("type") in ("alert", "impact") for c in sc.get("sfx", [])
        ):
            has_pattern_interrupt = True
        if sc.get("disclaimer"):
            has_disclaimer = True
        if sc.get("endCard"):
            end_card_obj = sc["endCard"]

        for term in find_unmapped_english_terms(narr):
            if term not in unmapped_terms:
                unmapped_terms.append(term)

    est_sec = round(total_words / 4.2, 1)

    # Compliance checks
    is_finance = any(t in full_text_lower for t in FINANCE_TRIGGER_TERMS)
    risky_hits = [r for r in RISKY_TIKTOK_CLAIMS if r in full_text_lower]
    for r in risky_hits:
        errors.append(f"TikTok policy risk: avoid guaranteed-profit phrase '{r}'.")
    if is_finance and not has_disclaimer:
        warnings.append("Finance/trading topic without compliance disclaimer.")

    voice_provider = project.get("voice", {}).get("provider", "edge-tts")
    if voice_provider == "edge-tts" and unmapped_terms:
        warnings.append(
            f"English terms without VI_TTS_PHONETICS mapping: {', '.join(unmapped_terms)}"
        )

    full_text_raw = "\n".join(sc.get("narration", "") for sc in scenes)
    slop = analyze_anti_slop_and_prosody(scenes, full_text_raw)

    # Anti-AI-Slop hard checks
    if len(slop["cliche_hits"]) >= 2:
        errors.append(
            f"AI-Slop detected ({len(slop['cliche_hits'])} văn mẫu AI): {', '.join(slop['cliche_hits'])}. "
            "Viết lại theo ngôn ngữ nói tự nhiên của người thật trước khi render!"
        )
    elif len(slop["cliche_hits"]) == 1:
        warnings.append(
            f"AI-Slop cliché detected: '{slop['cliche_hits'][0]}'. Hãy đổi sang câu nói tự nhiên, đi thẳng vào vấn đề."
        )
    if slop["run_on_clauses"]:
        bad = ", ".join(f"{sid} ({wc} từ)" for sid, wc in slop["run_on_clauses"][:3])
        warnings.append(
            f"Câu quá dài không ngắt nhịp ({bad}) — AI sẽ đọc đều đều! Hãy tách câu ngắn 6–14 từ kèm dấu phẩy/chấm."
        )
    if slop["short_punch_count"] < 2:
        warnings.append(
            "Thiếu câu ngắn đấm nhịp (2–10 từ) — dễ tạo cảm giác văn viết AI đều đều. Nên xen kẽ câu ngắn nhấn ý!"
        )
    if slop["concrete_count"] < 2:
        warnings.append(
            "Thiếu chi tiết cụ thể (con số, thông số, tên nút bấm/chỉ báo) — coi chừng bị chung chung kiểu AI Slop."
        )
    if not slop["has_prosody_variation"]:
        warnings.append(
            "Thiếu cấu hình nhấn giọng chống đều đều (`delivery.speed` / `delivery.emphasisWords` / `delivery.pauseBeforeMs` / `mood: warning`). "
            "Hãy thêm ít nhất 2 cảnh đổi nhịp tốc độ hoặc từ nhấn!"
        )

    # --- 100-Point Rubric Scoring (5 x 20 pts) ---
    # 1. Hook & 2s Đầu (0-20)
    first = scenes[0]
    first_narr = first.get("narration", "").lower()
    first_wc = len(first_narr.split())
    s_hook = 0
    if first.get("hookTitleStyle"):
        s_hook += 5
    if 10 <= first_wc <= 30:
        s_hook += 5
    elif first_wc > 0:
        s_hook += 2
    if not any(first_narr.startswith(f) for f in FLUFF_OPENERS):
        s_hook += 5
    if first.get("callout") or any(pw in first_narr for pw in HOOK_POWER_WORDS):
        s_hook += 5

    # 2. Nhịp Giữ Chân, Biến Thiên Câu & Điểm Nhấn Giọng Đọc (0-20)
    s_pacing = 0
    if 24.0 <= est_sec <= 44.0:
        s_pacing += 5
    elif 15.0 <= est_sec <= 55.0:
        s_pacing += 2
    if len(scenes) >= 4 and long_scenes == 0 and not slop["run_on_clauses"]:
        s_pacing += 5
    elif len(scenes) >= 2:
        s_pacing += 2
    if has_pattern_interrupt:
        s_pacing += 5
    if slop["has_prosody_variation"] and slop["short_punch_count"] >= 2:
        s_pacing += 5
    elif slop["has_prosody_variation"] or slop["short_punch_count"] >= 2:
        s_pacing += 3

    # 3. Giá Trị Thực Tế & Độ Cụ Thể (Anti-Vague Fluff, 0-20)
    s_value = 0
    if step_badge_count >= 2 or any(
        sc.get("visual", {}).get("kind") == "concept_cards" for sc in scenes
    ):
        s_value += 6
    elif step_badge_count >= 1:
        s_value += 3
    if len(visual_kinds_used) >= 2 or len(scenes) >= 4:
        s_value += 5
    elif len(visual_kinds_used) == 1:
        s_value += 2
    hl_ratio = scenes_with_good_hl / max(1, len(scenes))
    s_value += int(round(hl_ratio * 5))
    s_value += 4 if slop["concrete_count"] >= 3 else (2 if slop["concrete_count"] >= 1 else 0)

    # 4. CTA & Vòng Lặp Mở Open Loop (0-20)
    s_cta = 0
    if end_card_obj:
        s_cta += 8
        if end_card_obj.get("title") and len(end_card_obj["title"].strip()) >= 6:
            s_cta += 6
        if "@" in end_card_obj.get("ctaText", "") or "@" in project.get("channelHandle", ""):
            s_cta += 6

    # 5. An Toàn Chính Sách, TTS & Chống AI Slop (0-20)
    s_safety = 0
    if not risky_hits:
        s_safety += 6
    if (not is_finance) or has_disclaimer:
        s_safety += 4
    if voice_provider == "custom-audio" or not unmapped_terms:
        s_safety += 4
    elif len(unmapped_terms) <= 2:
        s_safety += 2
    if len(slop["cliche_hits"]) == 0:
        s_safety += 6
    elif len(slop["cliche_hits"]) == 1:
        s_safety += 2

    total_score = s_hook + s_pacing + s_value + s_cta + s_safety
    grade = (
        "XUẤT SẮC (Sẵn sàng đăng — Không AI Slop)"
        if total_score >= 90 and not errors
        else "ĐẠT CHUẨN (Sẵn sàng sản xuất)"
        if total_score >= 80 and not errors
        else "CẦN TINH CHỈNH THÊM"
    )

    print(f"=== Script QC & 100-Point Scorecard: {json_path.name} ===")
    print(f"Scenes: {len(scenes)} | Words: {total_words} | Est. duration: ~{est_sec}s | Voice: {voice_provider}")
    print("")
    print(f"  1. Hook & 2 giây đầu                      : {s_hook:>2}/20")
    print(f"  2. Nhịp giữ chân & Điểm nhấn chống đều đều: {s_pacing:>2}/20")
    print(f"  3. Giá trị thực tế & Độ cụ thể            : {s_value:>2}/20")
    print(f"  4. CTA & Vòng lặp mở (Open Loop)          : {s_cta:>2}/20")
    print(f"  5. An toàn chính sách, TTS & Chống AI Slop: {s_safety:>2}/20")
    print("  --------------------------------------------------")
    print(f"  TỔNG ĐIỂM                                 : {total_score:>2}/100  → {grade}")

    print("\n[ANTI-AI-SLOP & VOICE EMPHASIS REPORT]")
    print(f"  • Văn mẫu AI phát hiện  : {len(slop['cliche_hits'])} ({'SẠCH ✓' if not slop['cliche_hits'] else ', '.join(slop['cliche_hits'])})")
    print(f"  • Nhịp câu đấm ngắn     : {slop['short_punch_count']}/{slop['sentence_count']} câu ngắn (2–10 từ) | Câu dài quá hơi: {len(slop['run_on_clauses'])}")
    print(f"  • Chi tiết/thông số thật: {slop['concrete_count']} điểm cụ thể")
    prosody_desc = f"tốc độ={slop['speeds'] or 'mặc định'}, nhấn={slop['emphasis_scenes']} cảnh, ngắt hơi={slop['pause_scenes']} cảnh"
    print(f"  • Điểm nhấn giọng đọc   : {'CÓ BIẾN THIÊN ✓' if slop['has_prosody_variation'] else 'CÒN ĐỀU ĐỀU !'} ({prosody_desc})")

    if errors:
        print("\n[ERRORS — Bắt buộc sửa trước khi render]")
        for e in errors:
            print(f"  ✗ {e}")
    if warnings:
        print("\n[WARNINGS — Gợi ý tối ưu]")
        for w in warnings:
            print(f"  ! {w}")

    if write_sheet:
        base_out = ROOT if (os.access(ROOT, os.W_OK) and str(json_path).startswith(str(ROOT))) else Path.cwd()
        sheet_path = base_out / "research" / f"{project.get('id', json_path.stem)}_recording_sheet.md"
        export_recording_sheet(project, sheet_path)
        print(f"\nExported 1-take recording sheet -> {sheet_path}")

    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/validate_script.py projects/<name>.json")
        sys.exit(1)
    sys.exit(validate_project(Path(sys.argv[1]).resolve()))
