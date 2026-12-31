#!/usr/bin/env python3
"""
Automated Script & Project JSON QC Gate (Stage 0C):
Validates a drafted projects/<slug>.json BEFORE voice synthesis or Remotion rendering:
  1. Checks total & per-scene word counts and estimated TikTok runtime (~28-45s target).
  2. Verifies every highlightWord actually appears in its scene's narration.
  3. Detects English/acronym tokens missing from VI_TTS_PHONETICS (for Edge-TTS mode).
  4. Checks TikTok financial compliance (flags risky claim phrases & missing disclaimer).
  5. Validates scene visual kinds, required fields, and exports a clean recording sheet
     (research/<slug>_recording_sheet.md) ready for 1-take real-voice recording!
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_audio import VI_TTS_PHONETICS  # noqa: E402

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

COMMON_OK_ASCII = {
    "ok", "video", "app", "ai", "bot", "buy", "sell", "save", "pro",
    "vip", "top", "hot", "free", "link", "bio", "id", "sl", "tp", "rr",
}


def is_likely_english_term(tok: str, is_sentence_start: bool) -> bool:
    """Detect English brands, acronyms, or non-Vietnamese orthography without flagging unaccented Vietnamese words."""
    low = tok.lower()
    if low in COMMON_OK_ASCII or len(tok) < 2:
        return False
    # ALL CAPS acronym (RSI, MACD, EMA, OCO, XAUUSD)
    if tok.isupper() and len(tok) >= 2:
        return True
    # CamelCase / internal uppercase (TradingView, QuantNomad, SuperTrend, ChatGPT)
    if any(c.isupper() for c in tok[1:]):
        return True
    # Letters/patterns that never occur in native Vietnamese words
    if re.search(r"[fjwz]", low):
        return True
    if re.search(r"(sh|ck|oo|ee|tz|str|pl|pr|br|cr|dr|gr|st|sp|sk|xt|rt|rd|nd|ld|nt$|ing$|tion$|ment$|bot$|view$|trade)", low):
        return True
    # Capitalized proper noun appearing mid-sentence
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

    total_words = 0
    full_text_lower = ""
    has_disclaimer = False
    has_end_card = False
    unmapped_terms: list[str] = []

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
            warnings.append(f"[{sid}] Scene narration is long ({wc} words; recommend <= 32 words for snappy TikTok pacing).")

        hl = sc.get("highlightWords", [])
        if not hl:
            warnings.append(f"[{sid}] No highlightWords configured (subtitles will have no gold emphasis).")
        for kw in hl:
            if kw.lower() not in narr.lower():
                warnings.append(f"[{sid}] highlightWord '{kw}' does not appear verbatim in narration.")

        visual = sc.get("visual", {})
        vkind = visual.get("kind")
        if vkind not in VALID_VISUAL_KINDS:
            errors.append(f"[{sid}] Invalid visual.kind='{vkind}'. Allowed: {sorted(VALID_VISUAL_KINDS)}")

        if vkind == "screenshot_spotlight":
            img = visual.get("imageSrc", "")
            if img and not (ROOT / "public" / img).exists():
                warnings.append(f"[{sid}] Screenshot file not yet present at public/{img}.")

        if sc.get("disclaimer"):
            has_disclaimer = True
        if sc.get("endCard"):
            has_end_card = True

        for term in find_unmapped_english_terms(narr):
            if term not in unmapped_terms:
                unmapped_terms.append(term)

    # Global TikTok retention & pacing checks (~4.2 Vietnamese syllables/sec at +14% pace)
    est_sec = round(total_words / 4.2, 1)
    if total_words < 70:
        warnings.append(f"Total script is very short ({total_words} words, ~{est_sec}s). Sweet spot is 100-165 words (25-40s).")
    elif total_words > 180:
        warnings.append(f"Total script is long ({total_words} words, ~{est_sec}s). Consider tightening to <= 170 words for higher completion rate.")

    if not has_end_card:
        warnings.append("No endCard (Open Loop CTA) found on final scene — adding one significantly boosts follows.")

    # Finance compliance check
    is_finance = any(t in full_text_lower for t in FINANCE_TRIGGER_TERMS)
    if is_finance and not has_disclaimer:
        warnings.append("Finance/trading topic detected without a compliance disclaimer ('Nội dung hướng dẫn, không phải lời khuyên đầu tư').")
    for risky in RISKY_TIKTOK_CLAIMS:
        if risky in full_text_lower:
            errors.append(f"TikTok policy risk: avoid guaranteed-profit phrase '{risky}'.")

    voice_provider = project.get("voice", {}).get("provider", "edge-tts")
    if voice_provider == "edge-tts" and unmapped_terms:
        warnings.append(
            f"English/acronym terms without Vietnamese TTS phonetic mapping: {', '.join(unmapped_terms)} "
            f"(add to VI_TTS_PHONETICS in scripts/build_audio.py or set scene.ttsText for crisp pronunciation)."
        )

    # Print clean QC summary
    print(f"=== Script QC Report: {json_path.name} ===")
    print(f"Scenes: {len(scenes)} | Total words: {total_words} | Est. duration: ~{est_sec}s | Voice: {voice_provider}")
    print(f"End Card CTA: {'YES' if has_end_card else 'NO'} | Finance Disclaimer: {'YES' if has_disclaimer else 'NO'}")

    if errors:
        print("\n[ERRORS — Fix before render]")
        for e in errors:
            print(f"  ✗ {e}")
    if warnings:
        print("\n[WARNINGS — Recommended polish]")
        for w in warnings:
            print(f"  ! {w}")
    if not errors and not warnings:
        print("\n✓ PERFECT SCORE — Ready for production!")
    elif not errors:
        print("\n✓ PASSED (0 blocking errors) — Ready for production!")

    if write_sheet:
        sheet_path = ROOT / "research" / f"{project.get('id', json_path.stem)}_recording_sheet.md"
        export_recording_sheet(project, sheet_path)
        print(f"\nExported 1-take recording sheet -> {sheet_path}")

    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/validate_script.py projects/<name>.json")
        sys.exit(1)
    sys.exit(validate_project(Path(sys.argv[1]).resolve()))
