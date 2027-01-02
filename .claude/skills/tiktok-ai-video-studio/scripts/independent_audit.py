#!/usr/bin/env python3
"""
Independent Quality & Anti-AI-Slop Auditor (Automated Gate 1 + Gate 2):
Provides an objective, deterministic, bias-free audit separate from the authoring agent,
and generates blind review packets for a dedicated Independent Reviewer Agent (subagent
in Claude Code / Antigravity, or separate blind Critic Pass / fresh chat in Claude.ai).

Usage:
  # Gate 1 — Pre-render Script, Anti-AI-Slop, Prosody & Fact-Check Audit
  python3 scripts/independent_audit.py audit-script projects/<slug>.json [--out-dir review]

  # Gate 2 — Post-render Final MP4 Stream, Loudness, Dead-Air & 6-Frame Visual Contact Sheet Audit
  python3 scripts/independent_audit.py audit-video <active-project.json> <out.mp4> [--out-dir review] [--no-voice]
"""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from validate_script import (  # noqa: E402
    AI_SLOP_CLICHES,
    FINANCE_TRIGGER_TERMS,
    FLUFF_OPENERS,
    HOOK_POWER_WORDS,
    RISKY_TIKTOK_CLAIMS,
    VALID_VISUAL_KINDS,
    analyze_anti_slop_and_prosody,
    find_unmapped_english_terms,
)

# Extended translationese / corporate AI-slop phrases
EXTRA_TRANSLATIONESE = [
    "được thiết kế để",
    "mang lại trải nghiệm",
    "một cách dễ dàng",
    "không chỉ giúp bạn",
    "có thể thấy rằng",
    "hãy cùng nhau",
    "bước vào thế giới",
    "khám phá sức mạnh",
    "nâng tầm kỹ năng",
    "chìa khóa thành công",
]

UNRESOLVED_PLACEHOLDERS = [
    "[cần bạn xác nhận]",
    "[todo]",
    "tbd",
    "xxx",
    "@tenkenhcuaban",
    "@yourhandle",
]


def _resolve_out_dir(out_dir_arg: str | None) -> Path:
    if out_dir_arg:
        p = Path(out_dir_arg).expanduser().resolve()
    else:
        p = Path.cwd() / "review"
    p.mkdir(parents=True, exist_ok=True)
    return p


def audit_script(project_json: Path, out_dir: Path, strict_handle: bool = False) -> tuple[int, dict]:
    project = json.loads(project_json.read_text(encoding="utf-8"))
    slug = project.get("id") or project_json.stem
    scenes = project.get("scenes", [])
    if not scenes:
        report = {
            "gate": "script_audit",
            "slug": slug,
            "verdict": "REVISE",
            "score": 0,
            "blockingDefects": ["Project JSON has 0 scenes."],
            "warnings": [],
            "criteria": {},
        }
        return 1, report

    full_raw = "\n".join(sc.get("narration", "") for sc in scenes)
    full_low = full_raw.lower()
    total_words = len(full_raw.split())
    est_sec = round(total_words / 4.2, 1)

    slop = analyze_anti_slop_and_prosody(scenes, full_raw)
    all_cliches = list(slop["cliche_hits"])
    for ph in EXTRA_TRANSLATIONESE:
        if ph in full_low and ph not in all_cliches:
            all_cliches.append(ph)

    blocking: list[str] = []
    warnings: list[str] = []

    # --- Criterion 1: Hook 2s & Scroll-Stop Power (15 pts) ---
    first = scenes[0]
    first_narr = first.get("narration", "").strip().lower()
    first_wc = len(first_narr.split())
    c1 = 0
    if first.get("hookTitleStyle"):
        c1 += 4
    if 8 <= first_wc <= 30:
        c1 += 4
    elif first_wc > 0:
        c1 += 1
        warnings.append(f"Hook độ dài chưa tối ưu ({first_wc} từ; khuyên dùng 10–26 từ).")
    if not any(first_narr.startswith(f) for f in FLUFF_OPENERS):
        c1 += 4
    else:
        blocking.append("Hook mở đầu bằng câu chào hỏi/văn mẫu sáo rỗng (người xem lướt ngay trong 1 giây đầu).")
    if first.get("callout") or any(pw in first_narr for pw in HOOK_POWER_WORDS):
        c1 += 3

    # --- Criterion 2: Anti-AI-Slop & Spoken Vietnamese Authenticity (20 pts) ---
    c2 = 20
    if len(all_cliches) >= 2:
        c2 = 0
        blocking.append(
            f"AI-Slop bị chặn ({len(all_cliches)} cụm văn mẫu/dịch máy): {', '.join(all_cliches[:6])}."
        )
    elif len(all_cliches) == 1:
        c2 = 10
        warnings.append(f"Phát hiện 1 cụm văn mẫu AI: '{all_cliches[0]}' — nên viết lại tự nhiên hơn.")
    if slop["run_on_clauses"]:
        c2 = max(0, c2 - 5)
        bad = ", ".join(f"{sid} ({wc} từ)" for sid, wc in slop["run_on_clauses"][:3])
        warnings.append(f"Mệnh đề quá dài không ngắt hơi ({bad}) — dễ lộ giọng AI.")

    # --- Criterion 3: Rhythm Burstiness & Anti-Monotone Voice Prosody (15 pts) ---
    speeds = slop["speeds"]
    speed_spread = round(max(speeds) - min(speeds), 2) if len(speeds) >= 2 else 0.0
    c3 = 0
    if 24.0 <= est_sec <= 44.0:
        c3 += 4
    elif 15.0 <= est_sec <= 55.0:
        c3 += 2
    if slop["short_punch_count"] >= 2:
        c3 += 4
    elif slop["short_punch_count"] == 1:
        c3 += 2
        warnings.append("Chỉ có 1 câu ngắn đấm nhịp (2–10 từ); nên thêm ít nhất 1 câu ngắn nữa để phá nhịp đều đều.")
    else:
        warnings.append("Không có câu ngắn đấm nhịp (2–10 từ) — nhịp thoại dễ bị đều đều.")
    if speed_spread >= 0.08 or len(slop["delivery_tones"]) >= 3:
        c3 += 4
    elif slop["has_prosody_variation"]:
        c3 += 2
    else:
        blocking.append(
            "Thiếu biến thiên nhấn giọng (`delivery.speed` / `tone` / `pauseBeforeMs` / `emphasisWords`) — giọng AI sẽ đọc đều đều!"
        )
    if slop["emphasis_scenes"] >= 2 and slop["pause_scenes"] >= 1:
        c3 += 3
    elif slop["emphasis_scenes"] >= 1 or slop["pause_scenes"] >= 1:
        c3 += 1

    # --- Criterion 4: Fact-Check & Concrete Specificity (15 pts) ---
    unresolved_hits = [p for p in UNRESOLVED_PLACEHOLDERS if p in full_low or p in json.dumps(project, ensure_ascii=False).lower()]
    if not strict_handle:
        unresolved_hits = [u for u in unresolved_hits if not u.startswith("@")]
    c4 = 0
    if unresolved_hits:
        blocking.append(f"Còn thông tin chưa xác minh / placeholder chưa điền: {', '.join(unresolved_hits)}.")
    else:
        c4 += 6
    if slop["concrete_count"] >= 3:
        c4 += 9
    elif slop["concrete_count"] >= 1:
        c4 += 5
        warnings.append(f"Mới có {slop['concrete_count']} chi tiết cụ thể (con số/thông số/tên nút); khuyên dùng >= 3.")
    else:
        blocking.append("Nội dung quá chung chung (0 số liệu/thông số/tên nút cụ thể) — rủi ro AI Slop cao.")

    # --- Criterion 5: Visual-Narration Sync & Schema Integrity (10 pts) ---
    c5 = 10
    bad_visuals = []
    bad_hl = []
    for sc in scenes:
        sid = sc.get("id", "?")
        vis = sc.get("visual", {})
        if vis.get("kind") not in VALID_VISUAL_KINDS:
            bad_visuals.append(sid)
        narr_low = sc.get("narration", "").lower()
        for kw in sc.get("highlightWords", []):
            if kw.lower() not in narr_low:
                bad_hl.append(f"{sid}:{kw}")
    if bad_visuals:
        c5 -= 6
        blocking.append(f"Invalid visual.kind at scenes: {', '.join(bad_visuals)}.")
    if bad_hl:
        c5 = max(0, c5 - min(4, len(bad_hl) * 2))
        warnings.append(f"highlightWords không khớp nguyên văn lời thoại: {', '.join(bad_hl[:4])}.")

    # --- Criterion 6: Open Loop & CTA Strength (10 pts) ---
    c6 = 0
    end_card = next((sc["endCard"] for sc in scenes if sc.get("endCard")), None)
    if end_card:
        c6 += 4
        if len(str(end_card.get("title", "")).strip()) >= 6:
            c6 += 3
        if "@" in str(end_card.get("ctaText", "")) or "@" in str(project.get("channelHandle", "")):
            c6 += 3
    else:
        warnings.append("Thiếu End Card CTA / vòng lặp mở tập sau (Open Loop).")

    # --- Criterion 7: TikTok Policy & Compliance Safety (10 pts) ---
    c7 = 10
    risky_hits = [r for r in RISKY_TIKTOK_CLAIMS if r in full_low]
    is_finance = any(t in full_low for t in FINANCE_TRIGGER_TERMS)
    has_disclaimer = any(bool(sc.get("disclaimer")) for sc in scenes)
    if risky_hits:
        c7 -= 7
        blocking.append(f"Vi phạm chính sách TikTok (cam kết lợi nhuận): {', '.join(risky_hits)}.")
    if is_finance and not has_disclaimer:
        c7 = max(0, c7 - 4)
        blocking.append("Chủ đề tài chính/giao dịch BẮT BUỘC có dòng disclaimer miễn trừ trách nhiệm.")

    # --- Criterion 8: TTS Pronunciation & Clean Spoken Text (5 pts) ---
    c8 = 5
    if re.search(r"https?://|</?[a-z]+>", full_raw):
        c8 -= 3
        blocking.append("Lời thoại chứa URL hoặc thẻ HTML thô — TTS sẽ đọc lỗi.")
    unmapped = find_unmapped_english_terms(full_raw)
    if len(unmapped) > 3:
        c8 = max(0, c8 - 2)
        warnings.append(f"Nhiều thuật ngữ tiếng Anh chưa phiên âm ({', '.join(unmapped[:5])}).")

    total_score = c1 + c2 + c3 + c4 + c5 + c6 + c7 + c8
    verdict = "PASS" if (not blocking and total_score >= 85) else "REVISE"

    report = {
        "gate": "script_audit",
        "slug": slug,
        "auditedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "verdict": verdict,
        "score": total_score,
        "maxScore": 100,
        "stats": {
            "scenes": len(scenes),
            "words": total_words,
            "estDurationSec": est_sec,
            "clicheCount": len(all_cliches),
            "shortPunchSentences": slop["short_punch_count"],
            "concreteSpecifics": slop["concrete_count"],
            "speedSpread": speed_spread,
            "emphasisScenes": slop["emphasis_scenes"],
            "pauseScenes": slop["pause_scenes"],
        },
        "criteria": {
            "1_hook_2s": {"score": c1, "max": 15},
            "2_anti_ai_slop": {"score": c2, "max": 20},
            "3_prosody_rhythm": {"score": c3, "max": 15},
            "4_concrete_facts": {"score": c4, "max": 15},
            "5_visual_sync": {"score": c5, "max": 10},
            "6_open_loop_cta": {"score": c6, "max": 10},
            "7_policy_safety": {"score": c7, "max": 10},
            "8_tts_cleanliness": {"score": c8, "max": 5},
        },
        "blockingDefects": blocking,
        "warnings": warnings,
    }

    audit_path = out_dir / f"{slug}_script_audit.json"
    audit_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    # Also emit a clean Blind Independent Reviewer Packet (ZERO author excuses!)
    blind_md = out_dir / f"{slug}_blind_review_prompt.md"
    blind_lines = [
        f"# BLIND INDEPENDENT REVIEW PACKET — `{slug}`",
        "",
        "> **Vai trò của bạn:** Bạn là **Independent Quality & Anti-AI-Slop Reviewer (Độc lập 100%)**. Bạn KHÔNG phải người viết kịch bản này. Nhiệm vụ của bạn là **soi lỗi nghiêm khắc trước khi cho qua** — chủ động tìm ít nhất 2 điểm có thể làm tự nhiên hơn, kiểm tra xem còn quyết định nào thuộc quyền người dùng mà tác giả tự suy diễn không, rồi chốt `VERDICT: PASS` | `REVISE` | `BLOCK_NEED_USER_DECISION`.",
        "",
        "## 1. Kết Quả Kiểm Định Máy Tự Động (`independent_audit.py`)",
        f"- **Verdict máy:** `{verdict}` · **Điểm:** `{total_score}/100`",
        f"- **Blocking Defects:** {blocking or ['Không có']}",
        f"- **Warnings:** {warnings or ['Không có']}",
        "",
        "## 2. Kịch Bản Đầy Đủ Cần Soi Độc Lập",
    ]
    for i, sc in enumerate(scenes, 1):
        deliv = sc.get("delivery") or {}
        blind_lines.append(
            f"- **Cảnh {i} (`{sc.get('id')}` | visual=`{sc.get('visual',{}).get('kind')}` | delivery=`{deliv}`):**\n  > {sc.get('narration', '')}"
        )
    blind_lines.extend([
        "",
        "## 3. Tiêu Chí Chấm Độc Lập (Trả lời ngắn gọn theo đúng 4 mục)",
        "1. **Cảm giác người thật vs AI Slop:** Câu nào nghe còn giống văn dịch/văn mẫu AI?",
        "2. **Điểm nhấn giọng đọc:** Nhịp nhanh/chậm/ngắt nghỉ giữa các cảnh đã đủ tự nhiên chưa?",
        "3. **Quyết định của người dùng:** Có chỗ nào tác giả tự bịa thông số, tự chọn góc nội dung hoặc tên kênh chưa hỏi user không?",
        "4. **Phán quyết cuối cùng:** `VERDICT: PASS` / `VERDICT: REVISE` / `VERDICT: BLOCK_NEED_USER_DECISION` + danh sách sửa cụ thể từng cảnh.",
    ])
    blind_md.write_text("\n".join(blind_lines) + "\n", encoding="utf-8")

    _print_report(report, audit_path, extra_files=[("Blind Reviewer Packet", blind_md)])
    return (0 if verdict == "PASS" else 1), report


def _probe_mp4(mp4_path: Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_format", "-show_streams", "-of", "json",
        str(mp4_path),
    ]
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def _analyze_audio_vol_and_silence(mp4_path: Path) -> dict:
    # 1. Volume stats
    vol_res = subprocess.run(
        ["ffmpeg", "-i", str(mp4_path), "-af", "volumedetect", "-vn", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    mean_db = None
    max_db = None
    m1 = re.search(r"mean_volume:\s*(-?[0-9.]+)\s*dB", vol_res.stderr)
    m2 = re.search(r"max_volume:\s*(-?[0-9.]+)\s*dB", vol_res.stderr)
    if m1:
        mean_db = float(m1.group(1))
    if m2:
        max_db = float(m2.group(1))

    # 2. Unintended dead air (> 1.6s below -42 dB)
    sil_res = subprocess.run(
        ["ffmpeg", "-i", str(mp4_path), "-af", "silencedetect=noise=-42dB:d=1.6", "-vn", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    dead_spans = [float(x) for x in re.findall(r"silence_duration:\s*([0-9.]+)", sil_res.stderr)]
    return {"meanDb": mean_db, "maxDb": max_db, "deadAirSpansSec": dead_spans}


def _build_visual_contact_sheet(mp4_path: Path, duration_sec: float, out_png: Path) -> tuple[bool, list[float]]:
    """Extract 6 milestone frames and stitch into a 2x3 visual audit contact sheet."""
    from PIL import Image, ImageDraw, ImageStat

    fracs = [0.04, 0.18, 0.36, 0.56, 0.76, 0.93]
    labels = ["1. HOOK", "2. STEP 1", "3. INTERRUPT", "4. SOLUTION", "5. SETTINGS", "6. END CTA"]
    thumbs = []
    variances = []

    with tempfile.TemporaryDirectory() as td:
        for idx, (f, lbl) in enumerate(zip(fracs, labels)):
            ts = max(0.1, min(max(0.2, duration_sec - 0.15), duration_sec * f))
            frame_p = Path(td) / f"f_{idx}.png"
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{ts:.2f}", "-i", str(mp4_path), "-frames:v", "1", str(frame_p)],
                check=True,
            )
            im = Image.open(frame_p).convert("RGB")
            stat = ImageStat.Stat(im)
            avg_std = sum(stat.stddev) / 3.0
            variances.append(round(avg_std, 1))
            im.thumbnail((320, 568))
            draw = ImageDraw.Draw(im)
            draw.rectangle([0, 0, im.width, 28], fill=(10, 15, 28))
            draw.text((8, 7), f"{lbl} ({ts:.1f}s)", fill=(250, 204, 21))
            thumbs.append(im)

    tw, th = thumbs[0].size
    pad = 12
    sheet = Image.new("RGB", (tw * 3 + pad * 4, th * 2 + pad * 3), (11, 18, 32))
    for i, im in enumerate(thumbs):
        r, c = divmod(i, 3)
        sheet.paste(im, (pad + c * (tw + pad), pad + r * (th + pad)))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    all_non_blank = all(v >= 12.0 for v in variances)
    return all_non_blank, variances


def audit_video(
    active_json: Path,
    mp4_path: Path,
    out_dir: Path,
    no_voice: bool = False,
) -> tuple[int, dict]:
    project = json.loads(active_json.read_text(encoding="utf-8"))
    slug = project.get("id") or mp4_path.stem
    blocking: list[str] = []
    warnings: list[str] = []

    if not mp4_path.exists() or mp4_path.stat().st_size < 10_000:
        report = {
            "gate": "video_audit",
            "slug": slug,
            "verdict": "REVISE",
            "score": 0,
            "blockingDefects": [f"Rendered MP4 missing or empty: {mp4_path}"],
            "warnings": [],
        }
        return 1, report

    probe = _probe_mp4(mp4_path)
    streams = probe.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    dur_sec = float(probe.get("format", {}).get("duration", 0.0))
    size_mb = round(mp4_path.stat().st_size / (1024 * 1024), 2)

    # 1. Stream & 9:16 Aspect Integrity (20 pts)
    c1 = 0
    if v_stream and v_stream.get("codec_name") == "h264":
        c1 += 7
    else:
        blocking.append("Video stream is not H.264.")
    if a_stream and a_stream.get("codec_name") == "aac":
        c1 += 5
    else:
        blocking.append("Audio stream is missing or not AAC.")
    w = int(v_stream.get("width", 0)) if v_stream else 0
    h = int(v_stream.get("height", 0)) if v_stream else 0
    ratio = (h / float(w)) if w > 0 else 0.0
    if 1.70 <= ratio <= 1.85:
        c1 += 8
    else:
        blocking.append(f"Video is not vertical 9:16 ({w}x{h}, ratio={ratio:.2f}).")

    # 2. Audio Loudness & Clipping (20 pts)
    audio_stats = _analyze_audio_vol_and_silence(mp4_path)
    mean_db = audio_stats["meanDb"]
    max_db = audio_stats["maxDb"]
    c2 = 0
    if mean_db is not None:
        if -28.0 <= mean_db <= -10.0:
            c2 += 12
        elif no_voice and -38.0 <= mean_db <= -10.0:
            c2 += 12
        else:
            blocking.append(f"Âm lượng trung bình bất thường ({mean_db} dB) — có thể bị tắt tiếng hoặc quá nhỏ.")
    else:
        blocking.append("Không đo được âm lượng track audio.")
    if max_db is not None and max_db <= -0.1:
        c2 += 8
    elif max_db is not None:
        c2 += 5
        warnings.append(f"Đỉnh âm lượng gần ngưỡng vỡ tiếng ({max_db} dB).")

    # 3. Anti-Dead-Air Check (15 pts)
    dead = audio_stats["deadAirSpansSec"]
    c3 = 15
    if not no_voice and dead:
        c3 = max(0, 15 - len(dead) * 6)
        warnings.append(f"Phát hiện {len(dead)} khoảng im lặng kéo dài >1.6s ({dead}) — kiểm tra lại nhịp thoại.")

    # 4. Subtitle & Scene Timing Sync (15 pts)
    scenes = project.get("scenes", [])
    c4 = 15
    expected_sec = sum(sc.get("durationMs", 0) for sc in scenes) / 1000.0
    if abs(expected_sec - dur_sec) > 1.5:
        c4 -= 6
        warnings.append(f"Chênh lệch thời lượng MP4 ({dur_sec:.2f}s) so với kịch bản ({expected_sec:.2f}s).")
    empty_subs = [sc.get("id") for sc in scenes if not sc.get("subtitles")]
    if empty_subs:
        c4 -= 5
        blocking.append(f"Thiếu phụ đề ở các cảnh: {', '.join(empty_subs)}.")

    # 5. Visual Frame Extraction & Contact Sheet (20 pts)
    sheet_png = out_dir / f"{slug}_contact_sheet.png"
    non_blank, variances = _build_visual_contact_sheet(mp4_path, dur_sec, sheet_png)
    c5 = 20 if non_blank else 0
    if not non_blank:
        blocking.append(f"Phát hiện khung hình bị đen/rỗng (pixel stddev={variances}).")

    # 6. Mobile & Claude.ai Delivery Readiness (10 pts)
    c6 = 10
    if size_mb > 28.0:
        c6 -= 5
        warnings.append(f"Dung lượng MP4 ({size_mb} MB) gần giới hạn 30 MB của Claude.ai.")

    total_score = c1 + c2 + c3 + c4 + c5 + c6
    verdict = "PASS" if (not blocking and total_score >= 85) else "REVISE"

    report = {
        "gate": "video_audit",
        "slug": slug,
        "auditedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "verdict": verdict,
        "score": total_score,
        "maxScore": 100,
        "video": {
            "path": str(mp4_path),
            "resolution": f"{w}x{h}",
            "durationSec": round(dur_sec, 2),
            "sizeMB": size_mb,
            "voiceProvider": project.get("voice", {}).get("provider", "unknown"),
        },
        "audio": audio_stats,
        "visual": {
            "contactSheet": str(sheet_png),
            "frameStddev": variances,
            "allFramesNonBlank": non_blank,
        },
        "criteria": {
            "1_stream_9x16": {"score": c1, "max": 20},
            "2_audio_loudness": {"score": c2, "max": 20},
            "3_anti_dead_air": {"score": c3, "max": 15},
            "4_subtitle_sync": {"score": c4, "max": 15},
            "5_visual_frames": {"score": c5, "max": 20},
            "6_delivery_ready": {"score": c6, "max": 10},
        },
        "blockingDefects": blocking,
        "warnings": warnings,
    }

    audit_path = out_dir / f"{slug}_video_audit.json"
    audit_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    _print_report(report, audit_path, extra_files=[("Visual 2x3 Contact Sheet", sheet_png)])
    return (0 if verdict == "PASS" else 1), report


def _print_report(report: dict, json_path: Path, extra_files: list[tuple[str, Path]] | None = None):
    print(f"\n================ INDEPENDENT AUDIT ({report['gate'].upper()}) ================")
    print(f"Slug    : {report['slug']} | Score: {report['score']}/100 | VERDICT: {report['verdict']}")
    for k, v in report.get("criteria", {}).items():
        print(f"  - {k:<22}: {v['score']:>2}/{v['max']}")
    if report.get("blockingDefects"):
        print("\n[BLOCKING DEFECTS — CẤM XUẤT / PHẢI SỬA]")
        for b in report["blockingDefects"]:
            print(f"  ✗ {b}")
    if report.get("warnings"):
        print("\n[REVIEW NOTES]")
        for w in report["warnings"]:
            print(f"  ! {w}")
    print(f"\nAudit JSON : {json_path}")
    for lbl, p in (extra_files or []):
        print(f"{lbl:<11}: {p}")
    print("=======================================================================\n")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    cmd = sys.argv[1]
    args = list(sys.argv[2:])
    out_dir_arg = None
    if "--out-dir" in args:
        i = args.index("--out-dir")
        out_dir_arg = args[i + 1]
        del args[i : i + 2]
    out_dir = _resolve_out_dir(out_dir_arg)

    if cmd == "audit-script":
        strict_h = "--strict-handle" in args
        proj = Path(args[0]).expanduser().resolve()
        rc, _ = audit_script(proj, out_dir, strict_handle=strict_h)
        sys.exit(rc)
    elif cmd == "audit-video":
        no_v = "--no-voice" in args
        if len(args) < 2:
            print("Usage: python3 scripts/independent_audit.py audit-video <active-project.json> <out.mp4> [--out-dir review]")
            sys.exit(1)
        rc, _ = audit_video(
            Path(args[0]).expanduser().resolve(),
            Path(args[1]).expanduser().resolve(),
            out_dir,
            no_voice=no_v,
        )
        sys.exit(rc)
    else:
        print(f"Unknown command: {cmd}\n{__doc__}")
        sys.exit(1)


if __name__ == "__main__":
    main()
