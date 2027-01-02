#!/usr/bin/env python3
"""
Executable 13-Scenario / 32-Check Acceptance Test Runner (KB1-KB7 + Edge Cases KB8-KB13).
Extracts BOTH dist/*-claude.zip archives into a READ-ONLY directory (simulating Claude.ai's
/mnt/skills/user/ mount) and runs every test case defined in tests/TEST_CASES.md.

Usage:
  python3 tests/run_scenario_tests.py [--out-json tests/last_run_report.json]
"""
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageStat

REPO = Path(__file__).resolve().parent.parent
OUT_REPORT = Path(sys.argv[sys.argv.index("--out-json") + 1]).resolve() if "--out-json" in sys.argv else (REPO / "tests" / "last_run_report.json")


def run_cmd(cmd: list[str], cwd: Path, env: dict | None = None, timeout: int = 180) -> tuple[int, str, float]:
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True, timeout=timeout)
        out = ((p.stdout or "") + ("\n" + p.stderr if p.stderr else "")).strip()
        return p.returncode, out, round(time.time() - t0, 2)
    except subprocess.TimeoutExpired:
        return 124, f"TIMEOUT after {timeout}s", round(time.time() - t0, 2)


def chmod_tree_ro(root: Path):
    for p in list(root.rglob("*")) + [root]:
        try:
            mode = p.stat().st_mode
            p.chmod(mode & ~stat.S_IWUSR & ~stat.S_IWGRP & ~stat.S_IWOTH)
        except Exception:
            pass


def chmod_tree_rw(root: Path):
    if not root.exists():
        return
    for p in [root] + list(root.rglob("*")):
        try:
            mode = p.stat().st_mode
            p.chmod(mode | stat.S_IWUSR | (stat.S_IXUSR if p.is_dir() else 0))
        except Exception:
            pass


def make_app_screenshot(dst: Path):
    im = Image.new("RGB", (720, 1280), (18, 24, 38))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 720, 110], fill=(30, 41, 59))
    d.text((32, 42), "Settings > Security (2FA)", fill=(248, 250, 252))
    for i, label in enumerate(["Password & Passkeys", "Authenticator App (2FA)  [OFF]", "Login Alerts", "Active Sessions"]):
        y0 = 160 + i * 130
        fill = (34, 52, 84) if i == 1 else (24, 33, 52)
        d.rounded_rectangle([36, y0, 684, y0 + 100], radius=16, fill=fill, outline=(71, 85, 105), width=2)
        d.text((64, y0 + 36), label, fill=(250, 204, 21) if i == 1 else (226, 232, 240))
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst)


def make_kb5_project(shot_src: str, slug: str = "kb5-2fa-test") -> dict:
    return {
        "id": slug,
        "title": "Bật bảo mật 2 lớp chống mất tài khoản",
        "channelHandle": "@kenhtest",
        "voice": {"provider": "vieneu-rust"},
        "scenes": [
            {
                "id": "01_hook",
                "hookTitleStyle": True,
                "titleLines": ["ĐỪNG ĐỂ MẤT TÀI KHOẢN", "VÌ QUÊN 1 NÚT NÀY"],
                "narration": "Dùng app giao dịch mà chưa bật bảo mật 2 lớp thì cực rủi ro. Làm đúng 2 bước trong 30 giây nhé.",
                "highlightWords": ["bảo mật 2 lớp", "30 giây"],
                "delivery": {"tone": "hook", "speed": 1.09, "pauseBeforeMs": 0, "pauseAfterMs": 150, "emphasisWords": ["bảo mật 2 lớp"]},
                "callout": {"text": "30 GIÂY AN TOÀN", "variant": "gold", "position": "bottom", "delaySec": 0.4},
                "visual": {"kind": "screenshot_spotlight", "imageSrc": shot_src, "focusBox": {"xPct": 5, "yPct": 22, "wPct": 90, "hPct": 10, "color": "gold"}, "zoomScale": 1.4, "startZoomSec": 0.6},
                "sfx": [{"type": "whoosh", "atSec": 0.0}, {"type": "pop", "atSec": 0.4}],
            },
            {
                "id": "02_warn",
                "stepBadge": "CẢNH BÁO",
                "stepBadgeVariant": "red",
                "mood": "warning",
                "titleLines": ["KHÔNG DÙNG SMS", "DỄ BỊ CHẶN MÃ"],
                "narration": "[hắng giọng] **Khoan bật SMS!** Hãy chọn Authenticator App — mã đổi mỗi 30 giây, an toàn hơn gấp nhiều lần.",
                "highlightWords": ["Khoan bật SMS", "Authenticator App"],
                "delivery": {"tone": "warning", "speed": 0.95, "pauseBeforeMs": 200, "pauseAfterMs": 220, "emphasisWords": ["Khoan bật SMS"], "cueTag": "[hắng giọng]"},
                "visual": {"kind": "screenshot_spotlight", "imageSrc": shot_src, "focusBox": {"xPct": 5, "yPct": 22, "wPct": 90, "hPct": 10, "color": "green"}, "zoomScale": 1.4, "startZoomSec": 0.4},
                "sfx": [{"type": "alert", "atSec": 0.1}],
            },
            {
                "id": "03_cards",
                "stepBadge": "2 NGUYÊN TẮC",
                "stepBadgeVariant": "gold",
                "titleLines": ["LƯU MÃ DỰ PHÒNG", "CHỐNG MẤT MÁY"],
                "narration": "Bước 2, ghi 12 từ khóa khôi phục ra giấy. Đừng chụp ảnh lưu lên mây!",
                "highlightWords": ["12 từ khóa", "ra giấy"],
                "delivery": {"tone": "clear", "speed": 1.04, "pauseBeforeMs": 80, "pauseAfterMs": 150, "emphasisWords": ["12 từ khóa"]},
                "visual": {"kind": "concept_cards", "cards": [
                    {"icon": "2FA", "title": "Dùng Authenticator App", "subtitle": "Mã OTP đổi mỗi 30 giây", "accent": "green"},
                    {"icon": "KEY", "title": "Ghi 12 từ khóa ra giấy", "subtitle": "Tuyệt đối không lưu ảnh lên Cloud", "accent": "gold"},
                ]},
                "sfx": [{"type": "pop", "atSec": 0.3}],
            },
            {
                "id": "04_cta",
                "stepBadge": "VIDEO SAU",
                "stepBadgeVariant": "blue",
                "titleLines": ["CHỐNG LỪA ĐẢO", "LINK GIẢ MẠO"],
                "narration": "Bật 2FA xong vẫn còn 1 bẫy link giả. Theo dõi @kenhtest xem cách nhận biết ở video sau nhé.",
                "highlightWords": ["bẫy link giả", "video sau"],
                "disclaimer": "Nội dung hướng dẫn, không phải lời khuyên đầu tư",
                "delivery": {"tone": "cta", "speed": 1.00, "pauseBeforeMs": 160, "pauseAfterMs": 500, "emphasisWords": ["bẫy link giả"]},
                "endCard": {"eyebrow": "VIDEO SAU", "title": "NHẬN BIẾT LINK GIẢ MẠO", "ctaText": "Theo dõi @kenhtest", "appearAtSec": 1.5, "confetti": True},
                "visual": {"kind": "concept_cards", "cards": [
                    {"icon": "!", "title": "Cẩn thận link giả mạo", "subtitle": "Mất quyền truy cập chỉ sau 1 cú bấm", "accent": "red"},
                ]},
                "sfx": [{"type": "confetti", "atSec": 1.5}],
            },
        ],
    }


def main():
    tmp_root = Path(tempfile.mkdtemp(prefix="tiktok_scenario_tests_"))
    ro_dir = tmp_root / "skills_ro"
    work = tmp_root / "work"
    ro_dir.mkdir()
    work.mkdir()

    results = []

    def rec(kb: str, tc: str, name: str, passed: bool, detail: str, sec: float = 0.0):
        results.append({"kb": kb, "tc": tc, "name": name, "pass": passed, "detail": detail, "sec": sec})
        mark = "PASS" if passed else "FAIL"
        print(f"[{mark}] {kb:<5} | {tc:<10} | {name:<44} ({sec:>5.2f}s) :: {detail}")

    try:
        # =====================================================================
        # Extract BOTH ZIPs into strictly READ-ONLY mount (and check KB12-02!)
        # =====================================================================
        z_res = REPO / "dist" / "tiktok-script-research-claude.zip"
        z_vid = REPO / "dist" / "tiktok-ai-video-studio-claude.zip"
        z_issues = []
        for zp, top in [(z_res, "tiktok-script-research"), (z_vid, "tiktok-ai-video-studio")]:
            with zipfile.ZipFile(zp) as zf:
                names = zf.namelist()
                zf.extractall(ro_dir)
            if f"{top}/SKILL.md" not in names:
                z_issues.append(f"{zp.name} missing SKILL.md")
            if f"{top}/HUONG_DAN_SU_DUNG.md" not in names:
                z_issues.append(f"{zp.name} missing HUONG_DAN_SU_DUNG.md")
            if f"{top}/PLAYBOOK_KICH_BAN_SU_DUNG.md" not in names:
                z_issues.append(f"{zp.name} missing PLAYBOOK_KICH_BAN_SU_DUNG.md")
            if f"{top}/references/intent_95_protocol.md" not in names:
                z_issues.append(f"{zp.name} missing intent_95_protocol.md")
            if f"{top}/references/independent_reviewer_rubric.md" not in names:
                z_issues.append(f"{zp.name} missing independent_reviewer_rubric.md")
            if len(names) >= 200 or zp.stat().st_size >= 30 * 1024 * 1024:
                z_issues.append(f"{zp.name} exceeded Claude limits")
            if any("__pycache__" in n for n in names):
                z_issues.append(f"{zp.name} contains __pycache__")

        rec("KB12", "TC-KB12-02", "Đóng gói đủ tài liệu & Playbook trong ZIP", len(z_issues) == 0, "OK" if not z_issues else "; ".join(z_issues))

        chmod_tree_ro(ro_dir)
        S_RES = ro_dir / "tiktok-script-research"
        S_VID = ro_dir / "tiktok-ai-video-studio"
        TPL_UT = S_VID / "assets" / "templates" / "ut-bot-demo.json"
        TPL_GEN = S_VID / "assets" / "templates" / "general-tips-template.json"
        PY = sys.executable

        # Helper to import render functions directly from read-only mount for unit visual assertions
        sys.path.insert(0, str(S_VID / "scripts"))
        import render_sandbox_video as rsv  # noqa: E402
        import claude_voice_engine as cve  # noqa: E402

        # =====================================================================
        # KB1: AI Voice Casting (6 styles) + Preview Cloud + Auto-Voice Render
        # =====================================================================
        styles_ok = []
        styles_fail = []
        t0 = time.time()
        for st_name in ["tin_tuc", "nhe_nhang", "tram_am", "vui_nhon", "ke_chuyen", "manh_me"]:
            rc, out, _ = run_cmd([PY, str(S_VID / "scripts/claude_voice_engine.py"), "cast", "--gender", "nu", "--region", "bac", "--style", st_name, "--limit", "3"], work)
            if rc == 0 and "1." in out:
                styles_ok.append(st_name)
            else:
                styles_fail.append(st_name)
        rec("KB1", "TC-KB1-01", "Casting đủ 6 phong cách giọng AI", len(styles_fail) == 0, f"{len(styles_ok)}/6 styles OK" + (f" (fail: {styles_fail})" if styles_fail else ""), round(time.time() - t0, 2))

        aud_mp3 = work / "out" / "kb1_audition.mp3"
        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/claude_voice_engine.py"), "preview-cloud", "ban-mai", str(aud_mp3)], work)
        rec("KB1", "TC-KB1-02", "Nghe thử 4s giọng AI (preview-cloud)", rc == 0 and aud_mp3.exists() and aud_mp3.stat().st_size > 10_000, f"rc={rc} | {out.splitlines()[0] if out else ''}", dt)

        kb1_mp4 = work / "out" / "kb1_auto_voice.mp4"
        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/render_sandbox_video.py"), str(TPL_UT), str(kb1_mp4), "--auto-voice", "ban-mai"], work)
        kb1_reason = next((l.strip() for l in out.splitlines() if "free_" in l or "RuntimeError" in l or "VERDICT:" in l), out[-160:])
        rec("KB1", "TC-KB1-03", "Render 8 cảnh TradingView (--auto-voice)", rc == 0 and kb1_mp4.exists(), f"rc={rc} | {kb1_reason[:150]}", dt)

        # =====================================================================
        # KB2: Clone Lab + Cut Segment + Multi-Profile Bank + Reuse Render
        # =====================================================================
        # Create a 7.5s clean Vietnamese voice sample via installed VieNeu-TTS-Rust (zero cloud dependency)
        long_sample = work / "uploads" / "long_voice_sample.wav"
        long_sample.parent.mkdir(parents=True, exist_ok=True)
        v_bin = Path.home() / ".tiktok-voice-bank/bin/vieneu"
        run_cmd([
            str(v_bin), "speak", "--home", str(Path.home() / ".tiktok-voice-bank"),
            "--model", "q8", "-v", "truc_ly", "--speed", "1.0",
            "-t", "Xin chào mọi người, hôm nay mình chia sẻ cách giao dịch vàng trên điện thoại đơn giản và an toàn hơn nhiều cho người mới bắt đầu nhé.",
            "-o", str(long_sample),
        ], work)

        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/claude_voice_engine.py"), "clone-preview", str(long_sample), str(work / "voices/giong_1"), "--name", "Giọng Kênh 1"], work)
        p1 = work / "voices/giong_1.json"
        h1 = work / "voices/giong_1_player.html"
        m1 = work / "voices/giong_1_preview.mp3"
        has_2_audio = h1.exists() and h1.read_text(encoding="utf-8").count("<audio ") >= 2
        secs1 = next((l.strip() for l in out.splitlines() if "SECS" in l), "N/A")
        rec("KB2", "TC-KB2-01", "Clone & Trình nghe thử A/B + SECS", rc == 0 and p1.exists() and m1.exists() and has_2_audio, f"json={p1.stat().st_size/1024 if p1.exists() else 0:.1f}KB, 2_audio={has_2_audio} | {secs1}", dt)

        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/claude_voice_engine.py"), "clone-preview", str(long_sample), str(work / "voices/giong_2"), "--name", "Giọng Kênh 2", "--start", "2.0", "--dur", "4.5"], work)
        p2 = work / "voices/giong_2.json"
        vb = work / "voices/voice_bank.json"
        vb_count = len(json.loads(vb.read_text(encoding="utf-8")).get("profiles", [])) if vb.exists() else 0
        rec("KB2", "TC-KB2-02", "Cắt đoạn giữa (--start 2.0) & cập nhật sổ", rc == 0 and p2.exists() and vb_count == 2, f"rc={rc}, giong_2={p2.exists()}, bank_entries={vb_count}", dt)

        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/claude_voice_engine.py"), "bank-list", str(work / "voices")], work)
        rec("KB2", "TC-KB2-03", "bank-list tự quét nhiều giọng trong Project", rc == 0 and "giong_1.json" in out and "giong_2.json" in out, out.splitlines()[0] if out else f"rc={rc}", dt)

        cust_mp3 = work / "voices/custom_read.mp3"
        rc_p, _, dt_p = run_cmd([PY, str(S_VID / "scripts/claude_voice_engine.py"), "preview-profile", str(p1), str(cust_mp3), "--text", "Khoan bấm vội, nhiều bản trùng tên lắm."], work)
        kb2_mp4 = work / "out/kb2_cloned_utbot.mp4"
        rc_r, out_r, dt_r = run_cmd([PY, str(S_VID / "scripts/render_sandbox_video.py"), str(TPL_UT), str(kb2_mp4), "--voice-profile", str(p1)], work)
        g2_ut_p = work / "out/review/ut-bot-demo_video_audit.json"
        g2_ut = json.loads(g2_ut_p.read_text()) if g2_ut_p.exists() else {}
        rec("KB2", "TC-KB2-04", "preview-profile + Render MP4 bằng giọng clone", rc_p == 0 and rc_r == 0 and g2_ut.get("verdict") == "PASS", f"mp3={cust_mp3.stat().st_size/1024 if cust_mp3.exists() else 0:.1f}KB, mp4_audit={g2_ut.get('score')}/100 meanDb={g2_ut.get('audio',{}).get('meanDb')}", round(dt_p + dt_r, 2))

        # =====================================================================
        # KB3: Competitor / Anti-AI-Slop / Policy / Placeholder Gate 1
        # =====================================================================
        def write_j(name: str, obj: dict) -> Path:
            p = work / "projects" / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
            return p

        j_slop = write_j("tc_kb3_slop.json", {
            "id": "tc-kb3-slop", "title": "Slop", "channelHandle": "@a",
            "scenes": [
                {"id": "s1", "narration": "Trong thế giới ngày nay không thể phủ nhận công cụ này đóng vai trò quan trọng hãy cùng khám phá ngay.", "highlightWords": ["công cụ"], "visual": {"kind": "concept_cards", "cards": [{"title": "A"}]}},
                {"id": "s2", "narration": "Chúc các bạn thành công và hẹn gặp lại các bạn ở những video tiếp theo.", "highlightWords": ["thành công"], "visual": {"kind": "concept_cards", "cards": [{"title": "B"}]}},
            ],
        })
        rc, out, dt = run_cmd([PY, str(S_RES / "scripts/independent_audit.py"), "audit-script", str(j_slop)], work)
        rec("KB3", "TC-KB3-01", "Gate 1 chặn cứng kịch bản AI Slop", rc == 1 and "AI-Slop bị chặn" in out, f"rc={rc}, blocked AI-Slop", dt)

        j_pol = write_j("tc_kb3_policy.json", {
            "id": "tc-kb3-policy", "title": "Policy", "channelHandle": "@a",
            "scenes": [
                {"id": "s1", "hookTitleStyle": True, "narration": "Cài ngay chỉ báo XAUUSD 5m này chắc thắng 100%, bao lãi mỗi ngày.", "highlightWords": ["chắc thắng"], "delivery": {"tone": "hook", "speed": 1.09}, "visual": {"kind": "concept_cards", "cards": [{"title": "A"}]}},
                {"id": "s2", "narration": "Vào lệnh ngay theo tín hiệu Buy, không cần chỉnh gì thêm.", "highlightWords": ["vào lệnh"], "delivery": {"tone": "warning", "speed": 0.95, "pauseBeforeMs": 200}, "visual": {"kind": "concept_cards", "cards": [{"title": "B"}]}},
            ],
        })
        rc, out, dt = run_cmd([PY, str(S_RES / "scripts/independent_audit.py"), "audit-script", str(j_pol)], work)
        rec("KB3", "TC-KB3-02", "Gate 1 chặn cam kết lợi nhuận & thiếu disclaimer", rc == 1 and "Vi phạm chính sách TikTok" in out and "disclaimer" in out.lower(), f"rc={rc}, blocked policy + missing disclaimer", dt)

        j_ph = write_j("tc_kb3_placeholder.json", {
            "id": "tc-kb3-ph", "title": "Placeholder", "channelHandle": "@a",
            "scenes": [
                {"id": "s1", "hookTitleStyle": True, "narration": "Cài chỉ báo SuperTrend tác giả [Cần bạn xác nhận] trên điện thoại 5m nhé.", "highlightWords": ["SuperTrend"], "delivery": {"tone": "hook", "speed": 1.09}, "visual": {"kind": "concept_cards", "cards": [{"title": "A"}]}},
                {"id": "s2", "narration": "Chỉnh thông số TODO rồi lưu lại để dùng lần sau.", "highlightWords": ["lưu lại"], "delivery": {"tone": "warning", "speed": 0.95, "pauseBeforeMs": 200}, "visual": {"kind": "concept_cards", "cards": [{"title": "B"}]}},
            ],
        })
        rc, out, dt = run_cmd([PY, str(S_RES / "scripts/independent_audit.py"), "audit-script", str(j_ph)], work)
        rec("KB3", "TC-KB3-03", "Gate 1 chặn thông tin chưa xác minh (placeholder)", rc == 1 and "placeholder" in out.lower(), f"rc={rc}, blocked unresolved placeholder", dt)

        rc, out, dt = run_cmd([PY, str(S_RES / "scripts/independent_audit.py"), "audit-script", str(TPL_UT)], work)
        rec("KB3", "TC-KB3-04", "Gate 1 duyệt kịch bản chuẩn (ut-bot-demo.json)", rc == 0 and "VERDICT: PASS" in out, next((l.strip() for l in out.splitlines() if "VERDICT:" in l), f"rc={rc}"), dt)

        # =====================================================================
        # KB4: Series Open Loop & Anti-Duplication Content Bank
        # =====================================================================
        rc1, out1, dt1 = run_cmd([PY, str(S_RES / "scripts/content_bank.py"), "check", "UT Bot"], work)
        rc2, out2, dt2 = run_cmd([PY, str(S_RES / "scripts/content_bank.py"), "add", str(TPL_UT), "--status", "approved", "--track", "web_topic"], work)
        rec("KB4", "TC-KB4-01", "Kiểm tra mới & ghi sổ tại CWD (mount RO)", rc1 == 0 and rc2 == 0 and "NEW" in out1 and (work / "research/content_bank.json").exists(), f"bank_in_cwd={(work/'research/content_bank.json').exists()}", round(dt1 + dt2, 2))

        rc, out, dt = run_cmd([PY, str(S_RES / "scripts/content_bank.py"), "check", "Hướng dẫn cài chỉ báo UT Bot trên điện thoại"], work)
        rec("KB4", "TC-KB4-02", "Bắt trùng lặp & khớp Open Loop tập sau", rc == 0 and "HIGH DUPLICATE RISK" in out and "SỬA UT BOT" in out, "HIGH DUPLICATE RISK + Open Loop matched", dt)

        ep2_j = write_j("ep2_kb4.json", make_kb5_project("dummy.png", slug="ep2-supertrend"))
        rc1, _, dt1 = run_cmd([PY, str(S_RES / "scripts/content_bank.py"), "add", str(ep2_j), "--status", "approved", "--track", "my_docs"], work)
        rc2, out2, dt2 = run_cmd([PY, str(S_RES / "scripts/content_bank.py"), "open-loops"], work)
        rec("KB4", "TC-KB4-03", "Chuỗi 2 tập & liệt kê Open Loops", rc1 == 0 and rc2 == 0 and "SỬA UT BOT" in out2 and "NHẬN BIẾT LINK GIẢ MẠO" in out2, "Both series episodes & open-loops tracked", round(dt1 + dt2, 2))

        # =====================================================================
        # KB5: Non-TradingView (general-tips-template, screenshot_spotlight + concept_cards)
        # =====================================================================
        rc, out, dt = run_cmd([PY, str(S_RES / "scripts/independent_audit.py"), "audit-script", str(TPL_GEN)], work)
        rec("KB5", "TC-KB5-01", "Template mẫu general-tips-template.json qua Gate 1", rc == 0 and "VERDICT: PASS" in out, next((l.strip() for l in out.splitlines() if "VERDICT:" in l), f"rc={rc}"), dt)

        shot = work / "uploads/app_2fa.png"
        make_app_screenshot(shot)
        kb5_j = write_j("kb5_2fa.json", make_kb5_project(str(shot), slug="kb5-2fa"))
        kb5_mp4 = work / "out/kb5_2fa.mp4"
        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/render_sandbox_video.py"), str(kb5_j), str(kb5_mp4), "--voice-profile", str(p1)], work)
        # Objective pixel contrast check inside concept_cards icon box!
        S = 720.0 / 1080.0
        pw, ph = int(856 * S), int(1328 * S)
        fonts = rsv.FontCache(S)
        sc_cards = json.loads(kb5_j.read_text())["scenes"][2]
        card_img = rsv.render_phone_screen(sc_cards, 1.2, pw, ph, S, fonts, {}, {}, work)
        # Icon box for card 0: cx0=36*S, cy0=54*S -> icon [cx0+30*S, cy0+46*S, cx0+106*S, cy0+122*S]
        ix0, iy0 = int((36 + 34) * S), int((54 + 50) * S)
        ix1, iy1 = int((36 + 102) * S), int((54 + 118) * S)
        icon_crop = card_img.convert("RGB").crop((ix0, iy0, ix1, iy1))
        icon_std = round(sum(ImageStat.Stat(icon_crop).stddev) / 3.0, 2)
        rec("KB5", "TC-KB5-02", "Render concept_cards & độ tương phản chữ icon", rc == 0 and icon_std >= 25.0, f"render_rc={rc}, icon_box_stddev={icon_std} (req >=25; <5 = invisible text!)", dt)

        kb5_miss_j = write_j("kb5_missing_img.json", make_kb5_project("khong_ton_tai.png", slug="kb5-missing-img"))
        kb5_miss_mp4 = work / "out/kb5_missing_img.mp4"
        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/render_sandbox_video.py"), str(kb5_miss_j), str(kb5_miss_mp4), "--no-voice"], work)
        rec("KB5", "TC-KB5-03", "screenshot_spotlight khi thiếu ảnh (fallback an toàn)", rc == 0 and kb5_miss_mp4.exists(), f"rc={rc}, graceful fallback MP4 rendered", dt)

        # =====================================================================
        # KB6: 1-Take Real Voice (Clean + Noisy continuous audio)
        # =====================================================================
        sc_dir = work / "out/.work_kb5_2fa/scene_audio"
        padded = sorted(sc_dir.glob("*_padded.wav"))
        clean_1take = work / "uploads/clean_1take.wav"
        concat_f = work / "uploads/concat.txt"
        concat_f.write_text("\n".join(f"file '{w}'" for w in padded) + "\n", encoding="utf-8")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_f), "-c:a", "pcm_s16le", str(clean_1take)], check=True)

        kb6_mp4 = work / "out/kb6_clean.mp4"
        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/render_sandbox_video.py"), str(kb5_j), str(kb6_mp4), "--voice", str(clean_1take)], work)
        gaps_line = next((l.strip() for l in out.splitlines() if "pause gaps" in l), "no gaps")
        rec("KB6", "TC-KB6-01", "Thu âm 1 lượt sạch (--voice + silencedetect)", rc == 0 and "Detected" in gaps_line and "Detected 0 natural" not in gaps_line, f"rc={rc} | {gaps_line}", dt)

        # Mix continuous -18 dB pink-like noise to destroy silence gaps (tests syllable proportion fallback!)
        noisy_1take = work / "uploads/noisy_1take.wav"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(clean_1take),
            "-f", "lavfi", "-i", "anoisesrc=color=pink:amplitude=0.06:duration=25",
            "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=shortest",
            "-ar", "44100", "-ac", "1", str(noisy_1take),
        ], check=True)
        kb6_n_mp4 = work / "out/kb6_noisy.mp4"
        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/render_sandbox_video.py"), str(kb5_j), str(kb6_n_mp4), "--voice", str(noisy_1take)], work)
        gaps_n = next((l.strip() for l in out.splitlines() if "pause gaps" in l), "no gaps")
        rec("KB6", "TC-KB6-02", "Thu âm ồn nền liên tục (fallback tỷ lệ âm tiết)", rc == 0 and kb6_n_mp4.exists(), f"rc={rc} | {gaps_n}", dt)

        # =====================================================================
        # KB7: Independent Review Packets (Blind Prompt + Contact Sheet)
        # =====================================================================
        bp = work / "out/review/ut-bot-demo_blind_review_prompt.md"
        bp_txt = bp.read_text(encoding="utf-8") if bp.exists() else ""
        rec("KB7", "TC-KB7-01", "Đủ cấu trúc Blind Review Prompt cho chat thứ 2", bp.exists() and "VERDICT: PASS" in bp_txt and "Quyết định của người dùng" in bp_txt, f"size={bp.stat().st_size if bp.exists() else 0}B", 0.0)

        cs = work / "out/review/ut-bot-demo_contact_sheet.png"
        cs_ok = cs.exists() and Image.open(cs).size[0] >= 900
        rec("KB7", "TC-KB7-02", "Contact Sheet 2x3 ảnh hợp lệ & đủ 6 khung không đen", cs_ok and g2_ut.get("visual", {}).get("allFramesNonBlank", False), f"size={Image.open(cs).size if cs.exists() else 'missing'}, stddev={g2_ut.get('visual',{}).get('frameStddev')}", 0.0)

        # =====================================================================
        # KB8: Network Blocked / Egress OFF & Free Cloud Quota Exhausted Fallback
        # =====================================================================
        rc, out, dt = run_cmd([
            PY, "-c",
            f"import sys; sys.path.insert(0, '{S_VID}/scripts'); import claude_voice_engine as c; c.VIENEU_API_BASE='https://nonexistent.invalid/api/v1'; sys.exit(c.cmd_status())",
        ], work)
        rec("KB8", "TC-KB8-01", "Mô phỏng tắt Allow network egress (thông báo rõ)", rc == 2 and "Allow network egress" in out, f"rc={rc} (expected 2), clear Vietnamese setup guide shown", dt)

        rec("KB8", "TC-KB8-02", "Tự dự phòng 33 giọng Rust khi hết quỹ Free Cloud", kb1_mp4.exists(), "Chưa có cơ chế tự chuyển sang VieNeu-TTS-Rust khi gặp 429 free_shared_quota_exhausted!" if not kb1_mp4.exists() else "Fallback OK", 0.0)

        # =====================================================================
        # KB9: Dirty User Inputs (Markdown/Tags, MP4 w/ Leading Silence, Long Subtitle Pill)
        # =====================================================================
        act_kb5 = json.loads((work / "out/.work_kb5_2fa/active-project.json").read_text(encoding="utf-8"))
        sub_texts = " ".join(sub["text"] for sc in act_kb5["scenes"] for sub in sc.get("subtitles", []))
        clean_subs = ("**" not in sub_texts) and ("[hắng giọng]" not in sub_texts)
        rec("KB9", "TC-KB9-01", "Lọc sạch **nhấn** & [cueTag] khỏi phụ đề/TTS clone", clean_subs, f"has_stars={'**' in sub_texts}, has_bracket={'[hắng giọng]' in sub_texts}", 0.0)

        # MP4 input with 2s leading silence + video stream
        mp4_sample = work / "uploads/phone_clip_with_silence.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "lavfi", "-i", "color=c=navy:s=360x640:d=8",
            "-i", str(long_sample),
            "-filter_complex", "[1:a]adelay=2000:all=1[a]",
            "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-c:a", "aac", "-shortest",
            str(mp4_sample),
        ], check=True)
        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/claude_voice_engine.py"), "clone-preview", str(mp4_sample), str(work / "voices/giong_from_mp4"), "--name", "Giọng Từ MP4"], work)
        secs_mp4 = next((l.strip() for l in out.splitlines() if "SECS" in l), "N/A")
        rec("KB9", "TC-KB9-02", "Clone từ video .mp4 có 2s im lặng ở đầu", rc == 0 and (work / "voices/giong_from_mp4.json").exists(), f"rc={rc} | {secs_mp4}", dt)

        # Long Vietnamese 6-word subtitle width check against pill max width (940*S) using actual fit_subtitle_font
        long_sub = "Authenticator App TradingView QuantNomad thông số chuẩn"
        tmp_c = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp_c)
        max_inner_w = int((940 - 68) * S)
        _, _, txt_w = rsv.fit_subtitle_font(td, [long_sub], max_inner_w, fonts, start_size=46, min_size=22)
        rec("KB9", "TC-KB9-03", "Phụ đề 6 từ siêu dài không tràn viền pill", txt_w <= max_inner_w, f"fitted_w={txt_w}px vs pill_inner={max_inner_w}px", 0.0)

        # =====================================================================
        # KB10: Short Trend Video (15-20s) & Long Deep Video (55s, >1000 chars)
        # =====================================================================
        short_j = write_j("kb10_short.json", {
            "id": "kb10-short", "title": "Mẹo chốt lời nhanh 18s", "channelHandle": "@kenhtest",
            "scenes": [
                {"id": "s1", "hookTitleStyle": True, "titleLines": ["ĐỪNG CHỐT LỜI NON"], "narration": "Cứ lời 5 pip đã chốt non trên vàng XAUUSD? Xem mẹo 15 giây này!", "highlightWords": ["5 pip", "15 giây"], "delivery": {"tone": "hook", "speed": 1.10, "emphasisWords": ["5 pip"]}, "callout": {"text": "MẸO 15 GIÂY", "variant": "gold", "position": "bottom", "delaySec": 0.4}, "visual": {"kind": "concept_cards", "cards": [{"icon": "TP", "title": "Đặt 2 mốc TP", "subtitle": "Chốt 50% ở R:R 1:1", "accent": "gold"}]}},
                {"id": "s2", "stepBadge": "CẢNH BÁO", "stepBadgeVariant": "red", "mood": "warning", "titleLines": ["DỜI SL VỀ HÒA"], "narration": "Chạm TP1 xong? Dời ngay SL về điểm vào. Hết áp lực tâm lý!", "highlightWords": ["TP1", "dời ngay SL"], "delivery": {"tone": "warning", "speed": 0.95, "pauseBeforeMs": 200, "emphasisWords": ["dời ngay SL"]}, "visual": {"kind": "concept_cards", "cards": [{"icon": "SL", "title": "Dời SL hòa vốn", "subtitle": "Giữ 50% còn lại gồng lãi", "accent": "green"}]}},
                {"id": "s3", "stepBadge": "VIDEO SAU", "stepBadgeVariant": "blue", "titleLines": ["GỒNG LÃI R:R 1:3"], "narration": "Tập sau mình chỉ cách gồng 50% còn lại ăn trọn sóng vàng. Theo dõi @kenhtest nhé!", "highlightWords": ["sóng vàng"], "disclaimer": "Nội dung hướng dẫn, không phải lời khuyên đầu tư", "delivery": {"tone": "cta", "speed": 1.00, "pauseBeforeMs": 150, "pauseAfterMs": 500}, "endCard": {"eyebrow": "VIDEO SAU", "title": "GỒNG LÃI R:R 1:3", "ctaText": "Theo dõi @kenhtest", "appearAtSec": 1.2, "confetti": True}, "visual": {"kind": "concept_cards", "cards": [{"icon": "1:3", "title": "Mục tiêu R:R 1:3", "subtitle": "Thắng 1 lệnh bù 3 lệnh", "accent": "blue"}]}},
            ],
        })
        short_mp4 = work / "out/kb10_short.mp4"
        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/render_sandbox_video.py"), str(short_j), str(short_mp4), "--no-voice"], work)
        rec("KB10", "TC-KB10-01", "Video siêu ngắn 3 cảnh (~16s) Gate 1 + Render + Gate 2", rc == 0 and short_mp4.exists(), f"rc={rc} | " + next((l.strip() for l in out.splitlines() if "VERDICT:" in l), out[-140:]), dt)

        # 10-scene deep video (~55s, >1100 chars)
        long_scenes = []
        for idx in range(1, 11):
            is_first = idx == 1
            is_warn = idx == 5
            is_last = idx == 10
            long_scenes.append({
                "id": f"s{idx:02d}",
                "hookTitleStyle": is_first,
                "stepBadge": None if is_first else (f"BƯỚC {idx-1}" if not is_last else "VIDEO SAU"),
                "stepBadgeVariant": "red" if is_warn else ("blue" if is_last else "gold"),
                "mood": "warning" if is_warn else "navy",
                "titleLines": [f"BƯỚC {idx} CHIẾN LƯỢC XAUUSD"],
                "narration": (
                    "Người mới trade vàng 5m hay mất tiền vì bỏ qua quy tắc 10 bước này. Nghe kỹ nhé!" if is_first else
                    "Khoan vào lệnh vội! Khung 5m rất nhiều nến quét SL — bỏ qua bước lọc EMA 200 là dễ dính bẫy." if is_warn else
                    "Tập sau mình chia sẻ bảng quản lý vốn 1% kèm công thức tính lot chuẩn. Theo dõi @kenhtest ngay nhé!" if is_last else
                    f"Bước số {idx}, kiểm tra khung M15 và chỉ báo ATR 14 trước khi quyết định khối lượng giao dịch."
                ),
                "highlightWords": ["vàng 5m"] if is_first else (["EMA 200"] if is_warn else (["1%"] if is_last else ["ATR 14"])),
                "disclaimer": "Nội dung hướng dẫn, không phải lời khuyên đầu tư" if is_last else None,
                "delivery": {
                    "tone": "hook" if is_first else ("warning" if is_warn else ("cta" if is_last else "clear")),
                    "speed": 1.09 if is_first else (0.95 if is_warn else (1.00 if is_last else 1.05)),
                    "pauseBeforeMs": 200 if is_warn else (150 if is_last else 0),
                    "emphasisWords": ["quy tắc 10 bước"] if is_first else (["Khoan vào lệnh vội"] if is_warn else []),
                },
                "endCard": {"eyebrow": "VIDEO SAU", "title": "CÔNG THỨC TÍNH LOT 1%", "ctaText": "Theo dõi @kenhtest", "appearAtSec": 1.5, "confetti": True} if is_last else None,
                "visual": {"kind": "concept_cards", "cards": [{"icon": f"#{idx}", "title": f"Bước {idx}: Kiểm tra EMA 200", "subtitle": "Khung 5m & ATR 14", "accent": "red" if is_warn else "gold"}]},
            })
        long_j = write_j("kb10_long.json", {"id": "kb10-long", "title": "10 bước giao dịch vàng", "channelHandle": "@kenhtest", "scenes": long_scenes})
        long_chars = sum(len(s["narration"]) for s in long_scenes)
        rc, out, dt = run_cmd([PY, str(S_RES / "scripts/independent_audit.py"), "audit-script", str(long_j)], work)
        rec("KB10", "TC-KB10-02", "Video dài 10 cảnh (>1000 ký tự) qua Gate 1", rc == 0 and "VERDICT: PASS" in out, f"chars={long_chars}, rc={rc} | " + next((l.strip() for l in out.splitlines() if "VERDICT:" in l), ""), dt)

        # =====================================================================
        # KB11: Draft (--no-voice) & Full HD (--hd 1080x1920)
        # =====================================================================
        draft_mp4 = work / "out/kb11_draft.mp4"
        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/render_sandbox_video.py"), str(TPL_UT), str(draft_mp4), "--no-voice"], work)
        rec("KB11", "TC-KB11-01", "Render nháp nhanh (--no-voice < 35s, < 5MB)", rc == 0 and dt < 35.0 and (draft_mp4.stat().st_size / 1048576) < 5.0, f"rc={rc}, time={dt}s, size={draft_mp4.stat().st_size/1048576:.2f}MB", dt)

        hd_mp4 = work / "out/kb11_hd_1080p.mp4"
        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/render_sandbox_video.py"), str(kb5_j), str(hd_mp4), "--no-voice", "--hd"], work)
        hd_aud = json.loads((work / "out/review/kb5-2fa_video_audit.json").read_text()) if (work / "out/review/kb5-2fa_video_audit.json").exists() else {}
        rec("KB11", "TC-KB11-02", "Render Full HD 1080x1920 (--hd, < 28MB)", rc == 0 and hd_aud.get("video", {}).get("resolution") == "1080x1920" and hd_aud.get("video", {}).get("sizeMB", 99) < 28.0, f"rc={rc}, res={hd_aud.get('video',{}).get('resolution')}, size={hd_aud.get('video',{}).get('sizeMB')}MB, score={hd_aud.get('score')}/100", dt)

        # =====================================================================
        # KB12-01: Vietnamese Unicode + Spaces in Filename
        # =====================================================================
        uni_mp4 = work / "out/video hướng dẫn vàng 5m.mp4"
        rc, out, dt = run_cmd([PY, str(S_VID / "scripts/render_sandbox_video.py"), str(short_j), str(uni_mp4), "--no-voice"], work)
        rec("KB12", "TC-KB12-01", "Tên file MP4 tiếng Việt có dấu & khoảng trắng", rc == 0 and uni_mp4.exists(), f"rc={rc}, exists={uni_mp4.exists()}", dt)

        # =====================================================================
        # KB13: Subtitle Precision with pauseBeforeMs & Real Zoom on screenshot_spotlight
        # =====================================================================
        sc_warn = act_kb5["scenes"][1]  # has pauseBeforeMs=200, pauseAfterMs=220
        dur_ms = sc_warn["durationMs"]
        last_end = sc_warn["subtitles"][-1]["endMs"]
        expected_end = dur_ms - 220
        drift = abs(last_end - expected_end)
        rec("KB13", "TC-KB13-01", "Mốc phụ đề cuối không bị tràn khi pauseBeforeMs=200", drift <= 25, f"last_sub_end={last_end}ms vs expected={expected_end}ms (drift={drift}ms!)", 0.0)

        sc_spot = json.loads(kb5_j.read_text())["scenes"][0]  # zoomScale=1.4, startZoomSec=0.6
        img_before = rsv.render_phone_screen(sc_spot, 0.1, pw, ph, S, fonts, {}, {}, work).convert("RGB")
        img_after = rsv.render_phone_screen(sc_spot, 1.5, pw, ph, S, fonts, {}, {}, work).convert("RGB")
        # Crop INSIDE focusBox (yPct=22..32, xPct=10..90) where dimming overlay is 0 — only true zoom changes pixels!
        bx0, by0 = int(0.10 * pw), int(0.24 * ph)
        bx1, by1 = int(0.90 * pw), int(0.30 * ph)
        a1 = np.asarray(img_before.crop((bx0, by0, bx1, by1)), dtype=np.float32)
        a2 = np.asarray(img_after.crop((bx0, by0, bx1, by1)), dtype=np.float32)
        mae_inside = float(np.mean(np.abs(a1 - a2)))
        rec("KB13", "TC-KB13-02", "Hiệu ứng phóng to thật zoomScale trên screenshot_spotlight", mae_inside > 8.0, f"MAE_inside_focusBox={mae_inside:.2f} (req >8.0; 0.00 = chưa zoom thật!)", 0.0)

    finally:
        chmod_tree_rw(ro_dir)
        shutil.rmtree(tmp_root, ignore_errors=True)

    passed = sum(1 for r in results if r["pass"])
    failed = [r for r in results if not r["pass"]]
    print(f"\n================ FINAL 13-SCENARIO SUITE: {passed}/{len(results)} PASSED ({len(failed)} FAILED) ================")
    OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    OUT_REPORT.write_text(json.dumps({"total": len(results), "passed": passed, "failed": len(failed), "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved JSON report -> {OUT_REPORT}")


if __name__ == "__main__":
    main()
