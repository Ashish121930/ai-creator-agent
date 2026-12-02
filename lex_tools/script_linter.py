"""Retention Linter: finds the places in a script where viewers are likely to leave, before recording.

  python -m lex_tools.script_linter --script scripts/case6.md --out lint

Our analytics showed ~26 s average view duration, so the intro is the #1 fix. Rules (no AI needed):
  * Hook: the first 2 sentences must carry a number/name + stakes, and the promise of the video by ~20 s.
  * No slow openers ("Hi guys", "Welcome back", "In this video", channel intro before the hook).
  * Re-hooks: a question / twist / "but" / open loop at least every ~60-75 s (150 wpm).
  * Sentence length: long sentences (>28 words) are hard to follow by ear.
  * Number density: too many numbers in one sentence confuse; round them.
  * Payoff: the opening question must be answered near the end, plus a soft CTA (subscribe/comment topic).
With a Gemini key it also rewrites the first 20 seconds in 3 stronger ways.
"""
from __future__ import annotations

import argparse
import os
import re

from . import ai

WPM = 150
SLOW = r"\b(hi guys|hey guys|welcome back|in this video|before we (start|begin)|don'?t forget to subscribe|let'?s get started|today we('| a)re going to)\b"
LOOP = r"(\?|\bbut\b|\bhowever\b|\bhere'?s (the|where|what)\b|\bthe twist\b|\bremember\b|\bwait\b|\bnow\b|\bthat'?s when\b|\bin a (minute|moment)\b|\bwhich brings us\b|\bstill\b)"


def script_part(text):
    """Only the spoken script: the '## Script' / 'PART A' section when present."""
    m = re.search(r"^##\s*(Script|PART A)[^\n]*\n(.*?)(?=^##\s|\Z)", text, re.S | re.M | re.I)
    return m.group(2) if m else text


def spoken(text):
    lines = []
    for ln in script_part(text).splitlines():
        if re.match(r"^\s*(#|\[|\(|IMAGE|SCENE|VISUAL|ON-SCREEN|B-ROLL|PROMPT|>|\||`|_|-{3}|\*\*[A-Z ]+:\*\*)", ln, re.I):
            continue
        ln = re.sub(r"\*\*\[.*?\]\*\*|\*\*|__|\[.*?\]|\(.*?\)", "", ln).strip()
        if ln:
            lines.append(ln)
    return " ".join(lines)


def sentences(t):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", t) if len(s.strip()) > 2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--out", default="lint")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    txt = spoken(open(a.script).read())
    ss = sentences(txt)
    pos, t = [], 0.0
    for s in ss:
        pos.append(t)
        t += len(s.split()) / WPM * 60
    total = t
    issues, score = [], 100
    opening = " ".join(ss[:2])
    NUMW = r"\$?\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|hundred|thousand|million|billion|trillion|percent|half)\b"
    if not re.search(NUMW, opening, re.I):
        issues.append("🔴 Hook: the first 2 sentences have no number or amount. Open with the most surprising number.")
        score -= 12
    if not re.search(r"\b[A-Z][a-z]{2,}", " ".join(w for w in opening.split()[1:])):
        issues.append("🟠 Hook: no specific name/brand in the first 2 sentences.")
        score -= 6
    if re.search(SLOW, " ".join(ss[:6]), re.I):
        issues.append("🔴 Slow opener found in the first lines (hi/welcome/in this video). Cut it: start with the story.")
        score -= 12
    first20 = [s for s, p in zip(ss, pos) if p < 20]
    if not any(re.search(r"\?|\bwhy\b|\bhow\b|\bwho\b|\bby the end\b|\byou'?ll\b", s, re.I) for s in first20):
        issues.append("🟠 No clear promise/question in the first ~20 s (what will the viewer learn?).")
        score -= 8
    # re-hook gaps
    loops = [p for s, p in zip(ss, pos) if re.search(LOOP, s, re.I)]
    gaps, last = [], 0
    for p in loops + [total]:
        if p - last > 75:
            gaps.append((last, p))
        last = p
    for g0, g1 in gaps:
        issues.append(f"🟠 No re-hook between {int(g0 // 60)}:{int(g0 % 60):02d} and {int(g1 // 60)}:{int(g1 % 60):02d} "
                      f"({int(g1 - g0)} s). Add a question, twist or 'but here's the thing'.")
        score -= 4
    long_s = [s for s in ss if len(s.split()) > 28]
    for s in long_s[:8]:
        issues.append(f"🟡 Long sentence ({len(s.split())} words): \"{s[:110]}…\"")
    score -= min(10, 2 * len(long_s))
    dense = [s for s in ss if len(re.findall(r"\d[\d,.]*", s)) >= 4]
    for s in dense[:5]:
        issues.append(f"🟡 Too many numbers in one sentence: \"{s[:110]}…\" — keep 1-2, round them.")
    score -= min(8, 2 * len(dense))
    tail = " ".join(ss[-8:]).lower()
    if not re.search(r"subscribe|follow|comment|next case|case #", tail):
        issues.append("🟠 Ending: no soft CTA (comment which case next / subscribe for the next case file).")
        score -= 5
    L = [f"# ⏱️ Retention lint — {os.path.basename(a.script)}", "",
         f"**Score {max(0, score)}/100** · {len(txt.split())} spoken words ≈ {int(total // 60)}:{int(total % 60):02d} at {WPM} wpm · "
         f"{len(loops)} re-hooks", "", "## Fix list"] + ([f"- {i}" for i in issues] or ["- ✅ No problems found."])
    rew = ai.ask("Rewrite the first 20 seconds of this video script 3 different ways (cold open with the number / the twist / "
                 "the viewer's stakes). Max 55 words each, spoken American English, no hype words, keep facts exactly as "
                 "given, end each with the promise of the video.\n\nOPENING:\n" + " ".join(ss[:8]), temperature=0.7)
    if rew:
        L += ["", "## Stronger openings (AI, keep facts identical)", rew]
    out = f"{a.out}/{os.path.splitext(os.path.basename(a.script))[0]}_lint.md"
    open(out, "w").write("\n".join(L))
    open(f"{a.out}/latest.md", "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
