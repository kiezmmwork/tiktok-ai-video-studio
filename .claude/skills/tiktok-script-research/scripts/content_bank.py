#!/usr/bin/env python3
"""
Content Bank & Anti-Duplication Ledger (research/content_bank.json):
Tracks every researched/produced episode to prevent duplicate topics,
detects overlapping keywords via fuzzy matching, and lists pending
Open-Loop sequel hooks waiting for their next episode.

Usage:
  python3 scripts/content_bank.py check "Hướng dẫn cài chỉ báo UT Bot trên điện thoại"
  python3 scripts/content_bank.py add projects/ut-bot-demo.json --status produced --track web_topic
  python3 scripts/content_bank.py list
  python3 scripts/content_bank.py open-loops
"""
from datetime import datetime, timezone
from difflib import SequenceMatcher
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _resolve_bank_path() -> Path:
    env_p = os.environ.get("CONTENT_BANK_PATH")
    if env_p:
        return Path(env_p).expanduser().resolve()
    cwd = Path.cwd()
    if (cwd / "content_bank.json").exists():
        return cwd / "content_bank.json"
    if (cwd / "research" / "content_bank.json").exists():
        return cwd / "research" / "content_bank.json"
    if os.access(ROOT, os.W_OK) and (ROOT / "research" / "content_bank.json").exists():
        return ROOT / "research" / "content_bank.json"
    return cwd / "research" / "content_bank.json"


BANK_PATH = _resolve_bank_path()


def norm_text(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"[^\w\sÀ-ỹ]", " ", s)
    s = "".join(
        ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn"
    )
    return re.sub(r"\s+", " ", s.replace("đ", "d")).strip()


def load_bank() -> dict:
    if not BANK_PATH.exists():
        return {"version": 1, "entries": []}
    return json.loads(BANK_PATH.read_text(encoding="utf-8"))


def save_bank(bank: dict):
    BANK_PATH.parent.mkdir(parents=True, exist_ok=True)
    BANK_PATH.write_text(json.dumps(bank, ensure_ascii=False, indent=2), encoding="utf-8")


def similarity_score(a: str, b: str) -> float:
    na, nb = norm_text(a), norm_text(b)
    if not na or not nb:
        return 0.0
    seq = SequenceMatcher(None, na, nb).ratio()
    ta, tb = set(na.split()), set(nb.split())
    jacc = len(ta & tb) / max(1, len(ta | tb))
    # Coverage of the shorter phrase's content words (>= 3 chars)
    sa = {w for w in ta if len(w) >= 3}
    sb = {w for w in tb if len(w) >= 3}
    cov = len(sa & sb) / max(1, min(len(sa), len(sb))) if (sa and sb) else 0.0
    return round(max(seq, jacc * 1.1, cov * 0.92), 3)


def cmd_check(query: str):
    bank = load_bank()
    entries = bank.get("entries", [])
    if not entries:
        print("✓ Content Bank is empty — topic is 100% NEW.")
        return

    matches = []
    open_loop_hits = []
    for e in entries:
        title_sim = similarity_score(query, e.get("title", ""))
        slug_sim = similarity_score(query, e.get("slug", "").replace("-", " "))
        sim = max(title_sim, slug_sim)
        if sim >= 0.48:
            matches.append((sim, e))
        if e.get("openLoopNext"):
            ol_sim = similarity_score(query, e["openLoopNext"])
            if ol_sim >= 0.45:
                open_loop_hits.append((ol_sim, e))

    matches.sort(key=lambda x: x[0], reverse=True)
    open_loop_hits.sort(key=lambda x: x[0], reverse=True)

    if matches:
        print(f"⚠ Potential overlap found ({len(matches)} past episodes):")
        for sim, e in matches[:5]:
            level = "HIGH DUPLICATE RISK" if sim >= 0.68 else "RELATED"
            print(
                f"  - [{level} | {int(sim*100)}%] {e['slug']} ({e.get('status','draft')}): {e['title']}"
            )
    else:
        print(f"✓ No duplicate found across {len(entries)} past episodes — topic is NEW.")

    if open_loop_hits:
        print("\n🔗 Matches a pending Open-Loop sequel from a previous episode:")
        for sim, e in open_loop_hits[:3]:
            print(
                f"  - Sequel to '{e['slug']}' -> promised next: \"{e['openLoopNext']}\""
            )


def cmd_add(project_path: Path, status: str = "draft", track: str = "web_topic"):
    proj = json.loads(project_path.read_text(encoding="utf-8"))
    bank = load_bank()
    slug = proj["id"]
    scenes = proj.get("scenes", [])
    hook_text = scenes[0]["narration"] if scenes else ""

    open_loop_next = ""
    tags = []
    for sc in scenes:
        for kw in sc.get("highlightWords", []):
            if kw not in tags:
                tags.append(kw)
        if sc.get("endCard") and sc["endCard"].get("title"):
            open_loop_next = sc["endCard"]["title"]

    entry = {
        "slug": slug,
        "title": proj.get("title", slug),
        "channelHandle": proj.get("channelHandle", ""),
        "track": track,
        "status": status,
        "hookUsed": hook_text,
        "openLoopNext": open_loop_next,
        "tags": tags[:12],
        "projectFile": str(project_path.relative_to(ROOT))
        if str(project_path).startswith(str(ROOT))
        else str(project_path),
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    entries = [e for e in bank.get("entries", []) if e.get("slug") != slug]
    entries.append(entry)
    bank["entries"] = entries
    save_bank(bank)
    print(f"✓ Recorded '{slug}' ({status}) in {BANK_PATH} (total: {len(entries)} episodes)")


def cmd_list():
    bank = load_bank()
    entries = bank.get("entries", [])
    if not entries:
        print("Content Bank is empty.")
        return
    print(f"=== Content Bank ({len(entries)} episodes) ===")
    for i, e in enumerate(entries, 1):
        print(
            f"{i}. [{e.get('status','draft').upper()}] {e['slug']} — {e['title']}"
        )
        if e.get("openLoopNext"):
            print(f"   └─ Open Loop promised: {e['openLoopNext']}")


def cmd_open_loops():
    bank = load_bank()
    entries = bank.get("entries", [])
    titles = [e.get("title", "") for e in entries]
    pending = []
    for e in entries:
        ol = e.get("openLoopNext", "").strip()
        if not ol:
            continue
        fulfilled = any(similarity_score(ol, t) >= 0.60 for t in titles)
        if not fulfilled:
            pending.append((e["slug"], ol))

    if not pending:
        print("No pending Open-Loop sequels.")
        return
    print(f"=== Pending Open-Loop Sequels ({len(pending)}) ===")
    for slug, ol in pending:
        print(f"  • Promised at end of '{slug}' -> NEXT EPISODE: {ol}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "check" and len(sys.argv) >= 3:
        cmd_check(" ".join(sys.argv[2:]))
    elif cmd == "add" and len(sys.argv) >= 3:
        p = Path(sys.argv[2]).resolve()
        status = "draft"
        track = "web_topic"
        if "--status" in sys.argv:
            status = sys.argv[sys.argv.index("--status") + 1]
        if "--track" in sys.argv:
            track = sys.argv[sys.argv.index("--track") + 1]
        cmd_add(p, status=status, track=track)
    elif cmd == "list":
        cmd_list()
    elif cmd == "open-loops":
        cmd_open_loops()
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
