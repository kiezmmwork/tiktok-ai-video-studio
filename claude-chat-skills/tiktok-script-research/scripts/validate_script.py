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
]

HOOK_POWER_WORDS = [
    "miễn phí", "điện thoại", "đừng", "sai lầm", "bí mật", "90%",
    "cháy tài khoản", "tại sao", "người mới", "chỉ trong",
]

COMMON_OK_ASCII = {
    "ok", "video", "app", "ai", "bot", "buy", "sell", "save", "pro",
    "vip", "top", "hot", "free", "link", "bio", "id", "sl", "tp", "rr",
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

    # 2. Nhịp Giữ Chân & Pattern Interrupt (0-20)
    s_pacing = 0
    if 24.0 <= est_sec <= 44.0:
        s_pacing += 8
    elif 15.0 <= est_sec <= 55.0:
        s_pacing += 4
    if len(scenes) >= 4 and long_scenes == 0:
        s_pacing += 6
    elif len(scenes) >= 2:
        s_pacing += 3
    if has_pattern_interrupt:
        s_pacing += 6

    # 3. Giá Trị Thực Tế & Độ Rõ Ràng (0-20)
    s_value = 0
    if step_badge_count >= 2 or any(
        sc.get("visual", {}).get("kind") == "concept_cards" for sc in scenes
    ):
        s_value += 8
    elif step_badge_count >= 1:
        s_value += 4
    if len(visual_kinds_used) >= 2 or len(scenes) >= 4:
        s_value += 6
    elif len(visual_kinds_used) == 1:
        s_value += 3
    hl_ratio = scenes_with_good_hl / max(1, len(scenes))
    s_value += int(round(hl_ratio * 6))

    # 4. CTA & Vòng Lặp Mở Open Loop (0-20)
    s_cta = 0
    if end_card_obj:
        s_cta += 8
        if end_card_obj.get("title") and len(end_card_obj["title"].strip()) >= 6:
            s_cta += 6
        if "@" in end_card_obj.get("ctaText", "") or "@" in project.get("channelHandle", ""):
            s_cta += 6

    # 5. An Toàn Chính Sách TikTok & Kỹ Thuật TTS (0-20)
    s_safety = 0
    if not risky_hits:
        s_safety += 10
    if (not is_finance) or has_disclaimer:
        s_safety += 5
    if voice_provider == "custom-audio" or not unmapped_terms:
        s_safety += 5
    elif len(unmapped_terms) <= 2:
        s_safety += 3

    total_score = s_hook + s_pacing + s_value + s_cta + s_safety
    grade = (
        "XUẤT SẮC (Sẵn sàng đăng)"
        if total_score >= 90 and not errors
        else "ĐẠT CHUẨN (Sẵn sàng sản xuất)"
        if total_score >= 80 and not errors
        else "CẦN TINH CHỈNH THÊM"
    )

    print(f"=== Script QC & 100-Point Scorecard: {json_path.name} ===")
    print(f"Scenes: {len(scenes)} | Words: {total_words} | Est. duration: ~{est_sec}s | Voice: {voice_provider}")
    print("")
    print(f"  1. Hook & 2 giây đầu                 : {s_hook:>2}/20")
    print(f"  2. Nhịp giữ chân & Pattern Interrupt : {s_pacing:>2}/20")
    print(f"  3. Giá trị thực tế & Độ rõ ràng      : {s_value:>2}/20")
    print(f"  4. CTA & Vòng lặp mở (Open Loop)     : {s_cta:>2}/20")
    print(f"  5. An toàn chính sách & Kỹ thuật TTS : {s_safety:>2}/20")
    print("  ---------------------------------------------")
    print(f"  TỔNG ĐIỂM                            : {total_score:>2}/100  → {grade}")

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
