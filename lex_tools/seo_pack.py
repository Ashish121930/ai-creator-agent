"""Upload Pack: everything to paste when publishing, generated from the final script.

  python -m lex_tools.seo_pack --script scripts/case6.md --out upload --case 6 --video-url https://youtu.be/...

Gives: 3 titles (scored), YouTube description with chapters + sources + AI/music disclosure,
tags (<=500 chars), pinned comment, end-screen line, Shorts/Reels captions, Instagram caption +
hashtags, and a community post. Chapters are timed from the script's word count (~150 words/min)
unless a word-timing JSON (--words) from the voiceover is given.
"""
from __future__ import annotations

import argparse
import json
import os
import re

from . import ai
from .packaging_lab import score_title

DISCLOSURE = ("For education only. Not financial or legal advice. Made with an AI narrator voice and AI-assisted illustrations.")


def sections(script: str):
    """[(heading, words_before)] from '**[COLD OPEN]**' markers (our script format) or markdown headings."""
    from .script_linter import script_part
    body = script_part(script)
    out, words = [], 0
    for line in body.splitlines():
        for m in re.finditer(r"\*\*\[([^\]]+)\]\*\*|^\s*#{2,4}\s+(.+)$", line):
            h = (m.group(1) or m.group(2) or "").strip()
            if h and not re.search(r"(?i)re-?hook|mid-?roll|ad break", h):
                out.append((re.sub(r"(\d)([A-Z])", lambda m: m.group(1) + m.group(2).lower(), h.title()).replace("Cta", "CTA") if h.isupper() else h, words + len(re.findall(r"[A-Za-z0-9$%']+", line[:m.start()]))))
        words += len(re.findall(r"[A-Za-z0-9$%']+", re.sub(r"\*\*\[.*?\]\*\*", "", line)))
    return out, words


def ts(sec):
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}" if sec < 3600 else f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def chapters(script, words_json=None, wpm=150):
    secs, total = sections(script)
    if not secs:
        return []
    out = []
    for h, w in secs:
        t = w / wpm * 60
        out.append((t, h))
    out[0] = (0, out[0][1])
    # YouTube needs >=3 chapters, first at 0:00, each >=10s apart
    clean = []
    for t, h in out:
        if not clean or t - clean[-1][0] >= 10:
            clean.append((t, h))
    return clean if len(clean) >= 3 else []


SYS = """You write YouTube/Instagram upload copy for "The Detective Lex" (money stories as detective case files; US/UK/EU
audience; American English). Everything must match the script (no claims the video doesn't make). No clickbait words,
no financial advice. Keywords early in the description. Titles <=60 characters."""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--case", default="")
    ap.add_argument("--video-url", default="")
    ap.add_argument("--playlist-url", default="")
    ap.add_argument("--music", default="")
    ap.add_argument("--out", default="upload")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    script = open(a.script).read()
    ch = chapters(script)
    res = ai.ask("SCRIPT:\n" + script[:50000] + "\n\nReturn JSON with keys: titles (3), hook_desc (2 sentences that open the "
                 "description, include the main keyword), summary_bullets (4 'In this case:' bullets), tags (15-25 short tags), "
                 "sources (list of the sources the script names), pinned_comment (asks a question that invites a long reply + "
                 "asks which case next), shorts (3 objects {title<=60, caption}), ig_caption (hook line, 2 short lines, CTA "
                 "'Follow for Case #N', 5-8 hashtags), community_post (poll question + 3 options).",
                 system=SYS, json_mode=True, temperature=0.6) or {}
    titles = sorted(((score_title(t)[0], t) for t in res.get("titles", []) if isinstance(t, str)), reverse=True)
    desc = [res.get("hook_desc", "")]
    if res.get("summary_bullets"):
        desc += ["", "In this case:"] + [f"• {b}" for b in res["summary_bullets"]]
    if ch:
        desc += ["", "Chapters:"] + [f"{ts(t)} {h}" for t, h in ch]
    if a.playlist_url:
        desc += ["", f"▶ All Lex case files: {a.playlist_url}"]
    if res.get("sources"):
        desc += ["", "Sources:"] + [f"- {s}" for s in res["sources"]]
    desc += ["", DISCLOSURE]
    if a.music:
        desc += [f"Music: {a.music}"]
    desc += ["", "#moneystories #personalfinance #thedetectivelex"]
    tags, n = [], 0
    for t in res.get("tags", []) + ["the detective lex", "money explained"]:
        t = str(t).strip().lower()
        if t and t not in tags and n + len(t) + 1 <= 490:
            tags.append(t); n += len(t) + 1
    L = [f"# 📤 Upload Pack — Case #{a.case} ({os.path.basename(a.script)})", "",
         "## Titles (scored)"] + [f"- **{s}** {t} ({len(t)} chars)" for s, t in titles] + [
         "", "## Description", "```", "\n".join(desc).strip(), "```", "", "## Tags (paste)", "```", ", ".join(tags), "```",
         "", "## Pinned comment", "```", res.get("pinned_comment", ""), "```", "",
         "## Shorts / Reels"] + [f"- **{s.get('title', '')}** — {s.get('caption', '')}" for s in res.get("shorts", []) if isinstance(s, dict)] + [
         "", "## Instagram caption", "```", res.get("ig_caption", ""), "```", "", "## Community post", "```",
         json.dumps(res.get("community_post", ""), indent=1) if not isinstance(res.get("community_post"), str) else res.get("community_post", ""), "```",
         "", "## Checklist before publishing",
         "- [ ] Altered/synthetic content: YES (AI voice/illustrations)", "- [ ] Made for kids: NO", "- [ ] Category: Education (27)",
         "- [ ] End screen: best-for-viewer video + subscribe", "- [ ] Add to playlist", "- [ ] Thumbnail A/B (Test & Compare)",
         "- [ ] Fact check report has 0 ❌ and 0 ⚠️"]
    out = f"{a.out}/case{a.case or 'X'}_upload.md"
    open(out, "w").write("\n".join(L))
    open(f"{a.out}/latest.md", "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
