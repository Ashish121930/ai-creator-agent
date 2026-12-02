"""Packaging Lab: titles, hooks and thumbnail ideas for one topic, learned from what works in the niche.

  python -m lex_tools.packaging_lab --topic "Who gets Buffett's $157B" --title "WHO GETS BUFFETT'S $157B?" --out packaging

* Title Checker  : scores any title 0-100 with clear rules (length, number, stakes, curiosity, clickbait risk).
* Title Lab      : 15 new title options (AI), each scored by the same rules.
* Hook Lab       : 8 opening hooks (first 15 seconds) in different proven patterns.
* Thumbnail Lab  : 5 thumbnail concepts (<=4 words of text) + image prompts you can paste into ChatGPT yourself.
The niche patterns come from radar/videos.csv (the Niche Radar's public data): top outlier titles in money videos.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import re

from . import ai

POWER = r"\b(secret|hidden|real reason|why|how|nobody|never|finally|truth|lost|gets?|left|worth|paid|owes?|collapse\w*|fell|broke|rich|richest|billion\w*|million\w*)\b"
RISKY = r"\b(shocking|you won'?t believe|insane|gone wrong|exposed!!|must watch|100% guaranteed|get rich)\b"


def score_title(t: str) -> tuple[int, list[str]]:
    s, notes = 50, []
    n = len(t)
    if 35 <= n <= 60:
        s += 12
    elif n > 70:
        s -= 15; notes.append(f"too long ({n} chars, cut to ≤60)")
    elif n > 60:
        s -= 5; notes.append(f"{n} chars: end may be cut on phones")
    else:
        notes.append("short: add stakes or a name")
    if re.search(r"\$\s?\d|\d", t):
        s += 10
    else:
        notes.append("no number/$ amount")
    if re.search(POWER, t, re.I):
        s += 8
    if re.search(r"\?|\bwhy\b|\bhow\b|\bwho\b|\bwhat\b", t, re.I):
        s += 6
    if re.search(r"\b[A-Z][a-z]+(?:'s)?\b", t[1:]) or re.search(r"[A-Z]{2,}", t):
        s += 6                       # a specific name/brand
    caps = re.findall(r"\b[A-Z]{3,}\b", t)
    if len(caps) > 3 and not t.isupper():
        s -= 6; notes.append("too many ALL-CAPS words")
    if re.search(RISKY, t, re.I):
        s -= 20; notes.append("clickbait words: risk for trust + YouTube policy")
    if t.count("!") > 1:
        s -= 5
    first = t.split()[0].lower() if t.split() else ""
    if first in ("the", "a", "this", "my", "i"):
        s -= 3; notes.append("front-load the key word")
    return max(0, min(100, s)), notes


def niche_patterns(path="radar/videos.csv", k=25):
    if not os.path.exists(path):
        return []
    rows = []
    for r in csv.DictReader(open(path)):
        try:
            t = r["title"]
            if r["cats"] == "other" or r["short"] == "True":
                continue
            if sum(ord(c) > 127 for c in t) > 0.1 * len(t) or re.search(r"\b(gta|game|gaming|democrats?|republicans?|trump|biden)\b", t, re.I):
                continue
            rows.append((float(r["outlier"] or 0), int(r["views"] or 0), r["title"], r["channel"]))
        except (ValueError, KeyError):
            continue
    rows.sort(reverse=True)
    return rows[:k]


SYS = """You package videos for "The Detective Lex": money stories as detective case files for a US/UK/EU audience.
Style: specific names and dollar amounts, curiosity without lying, no clickbait words, American English, title <=60 chars.
Everything must be true to the video (YouTube misleading-metadata policy). Thumbnails: one clear subject, max 4 words."""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", required=True)
    ap.add_argument("--title", default="", help="optional: your current title(s), separated by |")
    ap.add_argument("--facts", default="", help="optional: key true facts the video covers")
    ap.add_argument("--out", default="packaging")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    pats = niche_patterns()
    L = [f"# 📦 Packaging Lab — {a.topic}", f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d} · titles, hooks, thumbnails", ""]
    if a.title:
        L += ["## Your title check"]
        for t in [x.strip() for x in a.title.split("|") if x.strip()]:
            sc, notes = score_title(t)
            L.append(f"- **{sc}/100** — {t}" + (f"  \n  _{'; '.join(notes)}_" if notes else ""))
        L.append("")
    ctx = "\n".join(f"- {t} ({ch}, {o:.1f}x channel median)" for o, v, t, ch in pats[:20])
    res = ai.ask(
        f"TOPIC: {a.topic}\nTRUE FACTS: {a.facts or '(use only what the topic states; do not invent numbers)'}\n\n"
        f"Top-performing titles in this niche right now (for patterns only, never copy):\n{ctx}\n\n"
        'Return JSON {"titles": [15 strings], "hooks": [{"pattern": "...", "line": "spoken first 15 seconds"} x8], '
        '"thumbnails": [{"text": "<=4 words", "subject": "...", "emotion": "...", "prompt": "full image prompt, 16:9, '
        'comic-noir detective style, gold border, money visible, text rendered exactly"} x5]}. '
        "Hook patterns to use: cold open with the number, the twist, the question, the stakes for the viewer, the contrast, "
        "the countdown, the 'everyone thinks X but', the case file opening.", system=SYS, json_mode=True, temperature=0.8)
    if isinstance(res, dict):
        tit = [t for t in res.get("titles", []) if isinstance(t, str)]
        scored = sorted(((score_title(t)[0], t) for t in tit), reverse=True)
        L += ["## Title options (scored)"] + [f"{i}. **{s}** — {t} ({len(t)} chars)" for i, (s, t) in enumerate(scored, 1)] + [""]
        L += ["## Hooks (first 15 seconds)"] + [f"- **{h.get('pattern', '')}:** {h.get('line', '')}" for h in res.get("hooks", []) if isinstance(h, dict)] + [""]
        L += ["## Thumbnail concepts", "_Paste a prompt into ChatGPT yourself; keep the text exactly as written._", ""]
        for i, t in enumerate(res.get("thumbnails", []), 1):
            if isinstance(t, dict):
                L += [f"**{i}. \"{t.get('text', '')}\"** — {t.get('subject', '')} · {t.get('emotion', '')}", f"> {t.get('prompt', '')}", ""]
    else:
        L += ["_AI not available today: only the title checker ran._", ""]
    if pats:
        L += ["## What wins in the niche now (top outliers, long videos)"] + [f"- {t} — {ch} · {o:.1f}x" for o, v, t, ch in pats[:12]]
    slug = re.sub(r"\W+", "_", a.topic.lower())[:40]
    open(f"{a.out}/{slug}.md", "w").write("\n".join(L))
    open(f"{a.out}/latest.md", "w").write("\n".join(L))
    print("\n".join(L[:60]))


if __name__ == "__main__":
    main()
