"""Fact Checker: every number, date, name and quote in a script, checked against the web.

  python -m lex_tools.fact_checker --script scripts/case6.md --out factcheck

1. Finds the checkable claims (AI, or a number/date/quote regex when there is no key).
2. Collects free public evidence for each claim (Wikipedia API + Google News RSS) and lets Gemini judge
   ONLY from that evidence (Google Search grounding is used instead if LEX_USE_GROUNDING=1 and the key has quota).
3. Writes a report: ✅ supported / ❌ contradicted / ⚠️ unclear, with the correct value and sources.

Nothing is "verified" without a source link. Anything unclear must be fixed or cut before recording.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re

from . import ai

CLAIM_RX = re.compile(r"[^.!?\n]*(?:\$?\d[\d,.]*\s?(?:%|percent|billion|million|trillion|years?|months?|days?)?|\b(?:19|20)\d\d\b|“[^”]+”|\"[^\"]+\")[^.!?\n]*[.!?]")
SYS = """You are a strict fact-checker for a finance YouTube channel. Use Google Search. Prefer primary sources
(court records, SEC filings, government data, company releases) and major outlets (Reuters, AP, WSJ, Bloomberg, BBC).
Never guess. If sources disagree or you cannot find one, say UNCLEAR."""


def extract_claims(text: str, limit: int):
    res = ai.ask("List every checkable factual claim in this script (numbers, dates, names, quotes, rankings, legal facts). "
                 "Merge duplicates. Keep each claim short and self-contained (include who/what). "
                 'Return {"claims": ["...", ...]}.\n\nSCRIPT:\n' + text[:60000], json_mode=True, temperature=0.1)
    if isinstance(res, dict) and res.get("claims"):
        return [c for c in res["claims"] if isinstance(c, str)][:limit]
    out, seen = [], set()
    for m in CLAIM_RX.finditer(text):
        c = " ".join(m.group(0).split())
        if len(c) > 25 and c not in seen:
            seen.add(c)
            out.append(c)
    return out[:limit]


UA = {"User-Agent": "LexFactChecker/1.0 (github.com/Ashish121930/ai-creator-agent)"}


def evidence(query: str):
    """Free public evidence: Wikipedia search API + Google News RSS. Returns [{'title','url','text'}]."""
    import html as _h
    import xml.etree.ElementTree as ET
    from urllib.parse import quote_plus
    import requests
    ev = []
    try:
        r = requests.get("https://en.wikipedia.org/w/api.php", headers=UA, timeout=20, params=dict(
            action="query", list="search", srsearch=query, srlimit=3, format="json"))
        for h in r.json().get("query", {}).get("search", []):
            t = h["title"]
            ex = requests.get("https://en.wikipedia.org/w/api.php", headers=UA, timeout=20, params=dict(
                action="query", prop="extracts", explaintext=1, exintro=0, titles=t, format="json")).json()
            txt = next(iter(ex.get("query", {}).get("pages", {}).values()), {}).get("extract", "")
            # keep the paragraphs that share words with the query
            qw = {w.lower() for w in re.findall(r"[A-Za-z0-9$]{4,}", query)}
            paras = [p for p in txt.split("\n") if sum(w in p.lower() for w in qw) >= 2][:6]
            ev.append(dict(title=f"Wikipedia: {t}", url="https://en.wikipedia.org/wiki/" + t.replace(" ", "_"),
                           text=" ".join(paras)[:2500]))
    except Exception as e:
        print("   wiki", e)
    try:
        r = requests.get(f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=en-US&gl=US&ceid=US:en", headers=UA, timeout=20)
        root = ET.fromstring(r.content)
        for it in list(root.iter("item"))[:8]:
            ev.append(dict(title=_h.unescape(it.findtext("title") or ""), url=it.findtext("link") or "",
                           text=(it.findtext("pubDate") or "")))
    except Exception as e:
        print("   news", e)
    return ev


def check(claim: str):
    q = ai.ask(f"Write one short web search query (max 8 words) to verify this claim: {claim}\nReply with the query only.",
               temperature=0.1) or claim[:80]
    q = q.strip().strip('"')[:120]
    ev = evidence(q)
    # Google Search grounding first (works on keys that have search quota), else judge on the evidence we fetched
    text, srcs = ai.ask_with_search(f"Claim: {claim}\nCheck it. Reply: VERDICT: SUPPORTED|CONTRADICTED|UNCLEAR / CORRECT: ... / NOTE: ...",
                                    system=SYS) if os.getenv("LEX_USE_GROUNDING") else (None, [])
    if not text:
        if not ev:
            return dict(verdict="UNCLEAR", correct="", note="no evidence found", sources=[], query=q)
        block = "\n\n".join(f"[{i}] {e['title']}\n{e['text']}" for i, e in enumerate(ev, 1))
        text = ai.ask(f"CLAIM: {claim}\n\nEVIDENCE (only use this, it may be incomplete):\n{block}\n\n"
                      "Reply in exactly this format:\nVERDICT: SUPPORTED | CONTRADICTED | UNCLEAR\n"
                      "CORRECT: <correct fact per the evidence, or 'not in evidence'>\nUSED: <evidence numbers, e.g. 1,4>\n"
                      "NOTE: <one short line>", system=SYS + " Judge ONLY from the evidence given.", temperature=0.1)
        if not text:
            return dict(verdict="NOT CHECKED", correct="", note="AI unavailable", sources=[dict(title=e["title"], url=e["url"]) for e in ev[:3]], query=q)
        used = [int(x) for x in re.findall(r"\d+", (re.search(r"USED:\s*(.+)", text) or [None, ""])[1])]
        srcs = [dict(title=ev[i - 1]["title"], url=ev[i - 1]["url"]) for i in used if 0 < i <= len(ev)]
    g = lambda k: (re.search(rf"{k}:\s*(.+)", text) or [None, ""])[1].strip()
    v = g("VERDICT").upper()
    v = "SUPPORTED" if "SUPPORT" in v else "CONTRADICTED" if "CONTRA" in v else "UNCLEAR"
    if v == "SUPPORTED" and not srcs:
        v = "UNCLEAR"           # no source link = not verified
    return dict(verdict=v, correct=g("CORRECT"), note=g("NOTE"), sources=srcs[:4], query=q)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", help="path to a script (.md/.txt)")
    ap.add_argument("--text", default="", help="or paste claims/text directly")
    ap.add_argument("--out", default="factcheck")
    ap.add_argument("--limit", type=int, default=40)
    a = ap.parse_args()
    text = open(a.script).read() if a.script else a.text
    if not text.strip():
        raise SystemExit("Give --script or --text")
    os.makedirs(a.out, exist_ok=True)
    claims = extract_claims(text, a.limit)
    print(f"{len(claims)} claims")
    rows = []
    for i, c in enumerate(claims, 1):
        r = check(c)
        r["claim"] = c
        ai.pace(3)
        rows.append(r)
        print(f"{i:02d} {r['verdict']:12s} {c[:90]}", flush=True)
        ai.pace(5)
    icon = {"SUPPORTED": "✅", "CONTRADICTED": "❌", "UNCLEAR": "⚠️", "NOT CHECKED": "⏸️"}
    cnt = {k: sum(r["verdict"] == k for r in rows) for k in icon}
    name = os.path.basename(a.script) if a.script else "pasted text"
    L = [f"# 🔎 Fact check — {name}", f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC", "",
         " · ".join(f"{icon[k]} {k.lower()}: {v}" for k, v in cnt.items()), "",
         "**Fix every ❌ and ⚠️ before recording.** A claim counts as checked only with a source link.", ""]
    for r in sorted(rows, key=lambda r: ["CONTRADICTED", "UNCLEAR", "NOT CHECKED", "SUPPORTED"].index(r["verdict"])):
        L.append(f"### {icon[r['verdict']]} {r['claim']}")
        if r["correct"]:
            L.append(f"- **Correct:** {r['correct']}")
        if r["note"]:
            L.append(f"- **Note:** {r['note']}")
        for s in r["sources"]:
            L.append(f"- [{s['title'] or 'source'}]({s['url']})")
        L.append("")
    base = re.sub(r"\W+", "_", os.path.splitext(name)[0])[:40]
    open(f"{a.out}/{base}.md", "w").write("\n".join(L))
    open(f"{a.out}/latest.md", "w").write("\n".join(L))
    json.dump(rows, open(f"{a.out}/{base}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
