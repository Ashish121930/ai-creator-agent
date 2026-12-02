"""News Hunter: today's money stories that could become a Lex case (US/UK/EU audience).

  python -m lex_tools.news_hunter --out news

Free, official/public RSS feeds only (no scraping, no keys needed):
  Google News RSS searches, BBC Business, Guardian Business, NPR Money, CNBC, MarketWatch,
  Yahoo Finance, Google Trends "Trending now" (US).
Stories are grouped by the names they share, scored by how many outlets carry them, how fresh
they are and how well they fit The Detective Lex (company stories, billionaires, money that
affects ordinary families, scams). If GEMINI_API_KEY is set, the top stories also get a
Lex angle: a title under 60 characters, a hook, and the facts to verify before scripting.

Outputs: news/report.md (read on the phone), news/latest.json, news/history.jsonl
"""
from __future__ import annotations

import argparse
import datetime as dt
import email.utils
import html
import json
import os
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from urllib.parse import quote_plus

import requests

from . import ai

NOW = dt.datetime.now(dt.timezone.utc)
UA = {"User-Agent": "Mozilla/5.0 (LexNewsHunter; +https://github.com/Ashish121930/ai-creator-agent)"}

GN = "https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"
GN_QUERIES = [
    "billionaire when:1d", "company bankruptcy when:1d", "lawsuit settlement billion when:1d",
    "inheritance estate will when:2d", "social security when:1d", "retirement savings when:1d",
    "credit card debt when:2d", "housing market prices when:1d", "layoffs when:1d", "tariffs prices when:1d",
    "scam fraud ponzi when:2d", "CEO resigns when:1d", "IPO when:2d", "Federal Reserve rates when:1d",
    "stock crash when:1d", "brand closing stores when:2d", "UK cost of living when:1d", "Europe economy when:1d",
]
FEEDS = {
    "BBC Business": "https://feeds.bbci.co.uk/news/business/rss.xml",
    "Guardian Business": "https://www.theguardian.com/uk/business/rss",
    "NPR Money": "https://feeds.npr.org/1017/rss.xml",
    "CNBC Top": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114",
    "CNBC Finance": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664",
    "MarketWatch": "https://feeds.content.dowjones.io/public/rss/mw_topstories",
    "Yahoo Finance": "https://finance.yahoo.com/news/rssindex",
}
TRENDS = "https://trends.google.com/trending/rss?geo=US"

FIT = {  # what kind of Lex case it could be -> weight
    "company_story": (r"\b(bankrupt\w*|collapse\w*|closing|shut(s|ting)? down|empire|founder|ceo|merger|acquisition|ipo|brand|chapter 11|stores?)\b", 1.6),
    "billionaire": (r"\b(billionaire|billion|richest|fortune|heir|inheritance|estate|will|net worth|musk|buffett|bezos|gates|zuckerberg)\b", 1.7),
    "family_money": (r"\b(social security|retire\w*|401\(?k\)?|pension|rent|mortgage|credit card|debt|savings|paycheck|wages?|taxes?|irs|insurance|student loans?)\b", 1.8),
    "scam": (r"\b(scam\w*|fraud\w*|ponzi|scheme|charged|indicted|sec charges|lawsuit|settle\w*)\b", 1.5),
    "prices": (r"\b(prices?|inflation|tariffs?|costs?|cheaper|expensive|shortage)\b", 1.3),
    "markets": (r"\b(stocks?|market|shares|dow|s&p|nasdaq|bitcoin|crypto|fed|rates?)\b", 0.8),
}
AVOID = r"\b(killed|dead|death toll|shooting|murder|war|attack|suicide|abuse)\b"   # tragedy: not a money explainer
OFF_AUDIENCE = r"\b(sensex|nifty|rupees?|crore|lakh|bse|nse|psx|karachi|naira|ringgit)\b|\.in$|openpress"
STOP = set("""a an the and or of to in on for with at by from as is are was were be been it its this that these those
new says said say after over under into about up down out more most than not no but if will would could can may
how why what who when where which you your our their his her he she they we i us them amid report reports year years
week day today first last next us uk u.s. u.k. inc co corp ltd plc group news live update updates video""".split())


def _get(url, timeout=20):
    try:
        r = requests.get(url, headers=UA, timeout=timeout)
        if r.status_code == 200:
            return r.content
        print(f"   {r.status_code} {url[:80]}")
    except requests.RequestException as e:
        print(f"   ERR {url[:80]} {e}")
    return None


def _date(s):
    if not s:
        return None
    try:
        d = email.utils.parsedate_to_datetime(s)
        return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
    except Exception:
        return None


def parse_rss(raw, feed):
    out = []
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        return out
    for it in root.iter("item"):
        title = html.unescape((it.findtext("title") or "").strip())
        src = it.find("source")
        outlet = (src.text.strip() if src is not None and src.text else feed)
        if " - " in title and feed.startswith("Google News"):
            title, _, outlet2 = title.rpartition(" - ")
            outlet = outlet2 or outlet
        out.append(dict(title=title, link=(it.findtext("link") or "").strip(), outlet=outlet, feed=feed,
                        date=_date(it.findtext("pubDate")),
                        desc=re.sub("<[^>]+>", " ", html.unescape(it.findtext("description") or ""))[:300]))
    return out


def collect():
    items = []
    for q in GN_QUERIES:
        raw = _get(GN.format(q=quote_plus(q)))
        if raw:
            items += parse_rss(raw, f"Google News: {q.split(' when')[0]}")
    for name, url in FEEDS.items():
        raw = _get(url)
        if raw:
            items += parse_rss(raw, name)
    trends = []
    raw = _get(TRENDS)
    if raw:
        try:
            root = ET.fromstring(raw)
            ns = {"ht": "https://trends.google.com/trending/rss"}
            for it in root.iter("item"):
                t = it.findtext("title") or ""
                traffic = it.findtext("ht:approx_traffic", namespaces=ns) or ""
                trends.append((t.strip(), traffic))
        except ET.ParseError:
            pass
    # drop markets the audience doesn't follow (India-only market noise etc.)
    items = [x for x in items if not re.search(OFF_AUDIENCE, x["title"] + " " + x["outlet"], re.I)]
    # keep last 72h, de-dup titles
    seen, keep = set(), []
    for x in items:
        if x["date"] and (NOW - x["date"]).total_seconds() > 72 * 3600:
            continue
        k = re.sub(r"\W+", " ", x["title"].lower()).strip()
        if not k or k in seen:
            continue
        seen.add(k)
        keep.append(x)
    return keep, trends


def keys(title):
    """Names and important words of a headline (used to group the same story across outlets)."""
    words = re.findall(r"[A-Za-z][A-Za-z0-9'&.-]+|\$[\d.,]+\s?(?:billion|million|trillion|bn|m)?", title)
    caps = {w.strip(".").lower() for w in words if w[0].isupper() and w.lower().strip(".") not in STOP and len(w) > 2}
    money = {w.lower() for w in words if w.startswith("$")}
    return caps | money


def cluster(items):
    """Group the same story across outlets. Only rare words count (idf), and a headline is compared
    with the group's seed headline, so unrelated stories don't chain together."""
    import math
    ks = [keys(x["title"]) for x in items]
    df = Counter(k for kk in ks for k in kk)
    n = max(1, len(items))
    idf = {k: math.log(n / c) for k, c in df.items()}
    rare = lambda kk: {k for k in kk if df[k] <= max(3, 0.02 * n)}
    groups = []
    order = sorted(range(len(items)), key=lambda i: items[i]["date"] or NOW, reverse=True)
    for i in order:
        k = rare(ks[i])
        best, bs = None, 0.0
        for g in groups:
            sh = k & g["seed"]
            w = sum(idf[x] for x in sh)
            if len(sh) >= 2 and w > bs:
                best, bs = g, w
        if best is not None and bs >= 7:
            best["items"].append(items[i])
        else:
            groups.append(dict(seed=set(k), keys=set(k), items=[items[i]]))
    return groups


def score(g, trend_words):
    titles = " ".join(i["title"] + " " + i["desc"] for i in g["items"]).lower()
    outlets = {i["outlet"] for i in g["items"]}
    fresh = min(((NOW - i["date"]).total_seconds() / 3600 for i in g["items"] if i["date"]), default=48)
    fits = {name: len(re.findall(rx, titles)) for name, (rx, _) in FIT.items()}
    fit = sum(min(3, n) * FIT[name][1] for name, n in fits.items())
    trend_hit = any(w in titles for w in trend_words)
    s = (len(outlets) ** 0.8) * 3 + fit * 1.5 + max(0, 36 - fresh) / 6 + (6 if trend_hit else 0)
    if re.search(AVOID, titles):
        s *= 0.35
    main = max(fits, key=fits.get) if any(fits.values()) else "general"
    return round(s, 1), main, sorted(outlets), round(fresh, 1), trend_hit


ANGLE_SYS = """You are the research editor of "The Detective Lex", a YouTube + Instagram channel that explains money
stories for a US/UK/European audience like a detective case file: follow the money, simple words, no hype.
Rules: never invent numbers; anything not in the headlines goes to "verify". YouTube-policy safe: no
misleading claims, no tragedy exploitation, no financial advice. Titles under 60 characters, American English."""


def angles(top):
    if not ai.available() or not top:
        return {}
    lines = []
    for n, g in enumerate(top, 1):
        heads = "; ".join(sorted({i["title"] for i in g["items"]})[:5])
        lines.append(f"{n}. [{g['main']}] {heads}")
    prompt = ("Here are today's money stories (numbered, with their headlines). For EACH number return a JSON object with keys: "
              "n, case_title (<=60 chars, curiosity + clear stakes), hook (one spoken line, <=20 words), "
              "why_viewers_care (1 sentence: what it means for a normal family's money), format "
              "('long 12-18 min' | 'short' | 'both' | 'skip'), evergreen (true/false), verify (list of 3 facts to check in primary sources), "
              "risk (anything that could break YouTube policy or need care, or ''). "
              "Return {\"stories\": [...]}.\n\n" + "\n".join(lines))
    res = ai.ask(prompt, system=ANGLE_SYS, json_mode=True, temperature=0.5)
    out = {}
    for s in (res or {}).get("stories", []) if isinstance(res, dict) else []:
        try:
            out[int(s.get("n"))] = s
        except (TypeError, ValueError):
            pass
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="news")
    ap.add_argument("--top", type=int, default=12)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    items, trends = collect()
    print(f"{len(items)} headlines, {len(trends)} Google trends")
    trend_words = [t.lower() for t, _ in trends if len(t) > 3]
    groups = cluster(items)
    for g in groups:
        g["score"], g["main"], g["outlets"], g["fresh_h"], g["trend"] = score(g, trend_words)
    groups.sort(key=lambda g: g["score"], reverse=True)
    top = groups[:a.top]
    ang = angles(top)

    L = [f"# 🕵️ News Hunter — {NOW:%Y-%m-%d %H:%M} UTC", "",
         f"{len(items)} headlines from {len({i['outlet'] for i in items})} outlets, grouped into {len(groups)} stories. "
         "Score = how many outlets carry it + freshness + fit for a Lex case. **Check every fact in the original source before scripting.**", ""]
    for n, g in enumerate(top, 1):
        x = ang.get(n, {})
        head = x.get("case_title") or g["items"][0]["title"]
        L.append(f"## {n}. {head}")
        L.append(f"**Score {g['score']}** · type: {g['main']} · {len(g['outlets'])} outlets · newest {g['fresh_h']}h ago"
                 + (" · 🔥 also a Google trend" if g["trend"] else ""))
        if x:
            L.append(f"- **Hook:** {x.get('hook', '')}")
            L.append(f"- **Why viewers care:** {x.get('why_viewers_care', '')}")
            L.append(f"- **Format:** {x.get('format', '')} · evergreen: {x.get('evergreen', '')}")
            if x.get("verify"):
                L.append("- **Verify first:** " + "; ".join(map(str, x["verify"])))
            if x.get("risk"):
                L.append(f"- ⚠️ **Care:** {x['risk']}")
        for i in sorted(g["items"], key=lambda i: i["date"] or NOW, reverse=True)[:4]:
            L.append(f"  - [{i['title']}]({i['link']}) — {i['outlet']}")
        L.append("")
    if trends:
        L += ["## Google Trends US right now", ", ".join(f"{t} ({tr})" for t, tr in trends[:20]), ""]
    open(f"{a.out}/report.md", "w").write("\n".join(L))
    js = [dict(rank=n, score=g["score"], type=g["main"], outlets=g["outlets"], trend=g["trend"],
               headlines=[dict(title=i["title"], link=i["link"], outlet=i["outlet"],
                               date=i["date"].isoformat() if i["date"] else None) for i in g["items"][:8]],
               angle=ang.get(n)) for n, g in enumerate(top, 1)]
    json.dump(dict(generated=NOW.isoformat(), stories=js), open(f"{a.out}/latest.json", "w"), indent=1)
    with open(f"{a.out}/history.jsonl", "a") as f:
        f.write(json.dumps(dict(date=NOW.isoformat(), top=[s["headlines"][0]["title"] for s in js])) + "\n")
    print("\n".join(L[:40]))


if __name__ == "__main__":
    main()
