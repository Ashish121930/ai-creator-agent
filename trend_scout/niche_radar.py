"""
Lex Niche Radar - competitor & trend intelligence for an English money/finance channel (US/UK/EU audience).

  python -m trend_scout.niche_radar --out radar            # full run (discovery + tracking + report)
  python -m trend_scout.niche_radar --out radar --no-search  # tracking only (uses ~0 search quota)

How it stays inside the free YouTube Data API quota (10,000 units/day):
  * discovery  : search.list (100 units) only for a capped number of queries per run
  * tracking   : each channel's public RSS feed (no API key, no quota) gives its latest 15 uploads
  * details    : videos.list / channels.list cost 1 unit per 50 ids
Everything is public data. No video downloads, no transcripts of other channels, no scraping of HTML pages.

Outputs (in --out):
  channels.csv   one row per tracked channel (subs, country, median views, category mix ...)
  videos.csv     every tracked video (views, outlier score, views/day, length, category, title features ...)
  history.jsonl  appended daily view snapshots (used for velocity on later runs)
  sponsors.csv   brands that sponsor channels in the niche (from public descriptions)
  report.md      the human-readable summary
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import os
import re
import statistics
import time
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

import requests

from .research import YT, _parse_dur

NOW = dt.datetime.now(dt.timezone.utc)
EN_COUNTRIES = {"US", "GB", "CA", "AU", "IE", "NZ", "DE", "NL", "SE", "DK", "NO", "FI", "FR", "ES", "IT", "CH", "AT", "BE", "PT", "PL", ""}

DISCOVERY_QUERIES = [
    "where did the money go", "how this company makes money", "the rise and fall of", "billionaire fortune explained",
    "inheritance estate explained", "personal finance explained", "money mistakes americans make", "why prices are rising",
    "company collapse explained", "scam exposed money", "how the rich avoid taxes", "economy explained 2026",
    "stock market crash explained", "the dark side of", "business documentary", "how banks make money",
    "retirement savings mistakes", "credit card debt trap", "housing market explained", "billionaire news",
    "unclaimed money", "brand downfall", "how much money", "money story animated", "finance animation explained",
]

CATS = {
    "trending_news": r"\b(just|breaking|now|today|this week|2026|announced|died|dies|lawsuit|ban|crash(ed)?|tariff|fed|layoffs?)\b",
    "company_story": r"\b(rise and fall|downfall|collapse|empire|how .* (became|built)|company|brand|ceo|founder|startup|bankrupt\w*)\b",
    "personal_finance": r"\b(budget|save|saving|debt|credit|retire\w*|401k|ira|paycheck|salary|rent|mortgage|frugal|emergency fund|money mistakes?)\b",
    "investing": r"\b(stock|stocks|invest\w*|etf|dividend|portfolio|s&p|market|trading|buy)\b",
    "economy": r"\b(econom\w*|inflation|recession|gdp|dollar|interest rates?|housing market|prices?)\b",
    "billionaires": r"\b(billionaire|billion|richest|net worth|fortune|wealth\w*|rich)\b",
    "scams_fraud": r"\b(scam|fraud|ponzi|exposed|lie|lied|fake|scheme)\b",
    "crypto": r"\b(crypto|bitcoin|btc|ethereum|coin)\b",
}
SPONSOR_RX = re.compile(r"(?:[Ss]ponsored by|[Tt]hanks to|[Tt]hank you to|[Bb]rought to you by|[Pp]artnered with|[Cc]heck out|[Ss]ign up for|[Tt]ry)\s+((?:[A-Z][A-Za-z0-9.&'-]+)(?:\s[A-Z][A-Za-z0-9&'-]+){0,2})")
FIN_RX = re.compile(r"(?i)(money|\$|billion|million|rich|wealth|financ|invest|stock|market|econom|bank|debt|credit|tax|retire|income|salary|price|cost|company|business|brand|ceo|fortune|crash|inflation|dollar|fed\b|housing|budget|save|saving|scam|fraud|bankrupt|empire|profit|trade|tariff|crypto|bitcoin|gold|401k|ira|social security)")
SPONSOR_STOP = {"The", "This", "Our", "My", "You", "Your", "Patreon", "Twitter", "Instagram", "Tiktok", "TikTok", "Discord", "Spotify", "Apple", "Google", "YouTube", "Youtube", "Facebook", "Linkedin", "LinkedIn", "Subscribe", "Watch", "Check"}


def rss_videos(cid, session):
    try:
        r = session.get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", timeout=20)
        if r.status_code != 200:
            return []
        root = ET.fromstring(r.content)
        ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
        return [e.find("yt:videoId", ns).text for e in root.findall("a:entry", ns)]
    except Exception:
        return []


def classify(title, desc):
    t = (title + " " + desc[:300]).lower()
    hits = [k for k, rx in CATS.items() if re.search(rx, t)]
    return hits or ["other"]


def chapters(desc):
    out = []
    for m in re.finditer(r"(?m)^\s*\(?((?:\d{1,2}:)?\d{1,2}:\d{2})\)?\s*[-–—|:]?\s*(.+)$", desc or ""):
        p = [int(x) for x in m.group(1).split(":")]
        s = p[-1] + 60 * p[-2] + (3600 * p[0] if len(p) == 3 else 0)
        out.append((s, m.group(2).strip()[:80]))
    return out if len(out) >= 3 and out[0][0] == 0 else []


def title_feats(t):
    w = t.split()
    return dict(words=len(w), chars=len(t), has_number=bool(re.search(r"\d", t)), has_dollar="$" in t,
                question="?" in t, why_how=bool(re.match(r"(?i)(why|how|what|who|where|when)\b", t)),
                caps_words=sum(1 for x in w if len(x) > 2 and x.isupper()), colon_pipe=bool(re.search(r"[:|]", t)))


def thumb_colors(vid, session, k=3):
    try:
        from PIL import Image
        r = session.get(f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg", timeout=15)
        im = Image.open(io.BytesIO(r.content)).convert("RGB").resize((64, 36))
        q = im.quantize(colors=k, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette()[: 3 * k]
        cnt = sorted(q.getcolors(), reverse=True)
        return ["#%02x%02x%02x" % tuple(pal[3 * i:3 * i + 3]) for _, i in cnt]
    except Exception:
        return []


def color_name(hx):
    r, g, b = int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)
    mx, mn = max(r, g, b), min(r, g, b)
    if mx < 50: return "black"
    if mn > 200: return "white"
    if mx - mn < 25: return "gray"
    if r == mx and g > 150 and b < 120: return "yellow"
    if r == mx and g < 110: return "red"
    if r == mx: return "orange/brown"
    if g == mx: return "green"
    return "blue"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="radar")
    ap.add_argument("--max-search", type=int, default=30, help="max search.list calls this run (100 units each)")
    ap.add_argument("--no-search", action="store_true")
    ap.add_argument("--min-subs", type=int, default=5000)
    ap.add_argument("--max-channels", type=int, default=1500)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    yt = YT()
    ses = requests.Session(); ses.headers["User-Agent"] = "LexNicheRadar/1.0 (+public RSS)"

    # ---------------- channel pool: seeds + previously found + new discovery
    pool = set()
    for f in ("trend_scout/radar_seeds.txt", f"{a.out}/channel_ids.txt"):
        if os.path.exists(f):
            pool |= {l.strip() for l in open(f) if l.strip().startswith("UC")}
    found = Counter()
    if not a.no_search:
        since = (NOW - dt.timedelta(days=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
        qs = DISCOVERY_QUERIES[:]
        day = NOW.timetuple().tm_yday
        qs = qs[day % len(qs):] + qs[:day % len(qs)]          # rotate so every query gets its turn
        for i, q in enumerate(qs[: a.max_search]):
            try:
                r = yt.get("search", 100, part="snippet", q=q, type="video", order="viewCount", maxResults=50,
                           publishedAfter=since, relevanceLanguage="en", regionCode="US" if i % 2 == 0 else "GB")
            except requests.HTTPError as e:
                print("search stopped:", e.response.status_code); break
            for it in r.get("items", []):
                found[it["snippet"]["channelId"]] += 1
            time.sleep(2.5)
        pool |= set(found)
    print("pool", len(pool), "units", yt.units)

    # ---------------- channel details (1 unit / 50)
    chans = {}
    ids = list(pool)
    for i in range(0, len(ids), 50):
        try:
            r = yt.get("channels", 1, part="snippet,statistics,brandingSettings", id=",".join(ids[i:i + 50]))
        except requests.HTTPError as e:
            print("channels stopped:", e.response.status_code); break
        for c in r.get("items", []):
            sn, st = c["snippet"], c.get("statistics", {})
            subs = int(st.get("subscriberCount", 0) or 0)
            country = sn.get("country", "") or ""
            lang = (sn.get("defaultLanguage") or c.get("brandingSettings", {}).get("channel", {}).get("defaultLanguage") or "")
            if subs < a.min_subs or country not in EN_COUNTRIES or (lang and not lang.startswith("en")):
                continue
            chans[c["id"]] = dict(cid=c["id"], name=sn["title"], subs=subs, country=country or "?",
                                  videos=int(st.get("videoCount", 0) or 0), views=int(st.get("viewCount", 0) or 0),
                                  created=sn.get("publishedAt", "")[:10], handle=sn.get("customUrl", ""))
    chans = dict(sorted(chans.items(), key=lambda kv: -kv[1]["subs"])[: a.max_channels])
    print("channels kept", len(chans), "units", yt.units)

    # ---------------- latest uploads via RSS (no quota)
    vids_by_ch = {}
    for n, cid in enumerate(chans):
        vids_by_ch[cid] = rss_videos(cid, ses)
        if n % 50 == 0: time.sleep(1)
    allv = [v for vs in vids_by_ch.values() for v in vs]
    print("rss videos", len(allv))

    # ---------------- video details (1 unit / 50)
    videos = []
    for i in range(0, len(allv), 50):
        try:
            r = yt.get("videos", 1, part="snippet,statistics,contentDetails", id=",".join(allv[i:i + 50]))
        except requests.HTTPError as e:
            print("videos stopped:", e.response.status_code); break
        for v in r.get("items", []):
            sn, st = v["snippet"], v.get("statistics", {})
            lang = sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or ""
            if lang and not lang.startswith("en"):
                continue
            pub = dt.datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
            days = max((NOW - pub).total_seconds() / 86400, 0.05)
            secs = _parse_dur(v["contentDetails"].get("duration"))
            desc = sn.get("description", "")
            videos.append(dict(id=v["id"], cid=sn["channelId"], channel=sn["channelTitle"], title=sn["title"],
                               published=sn["publishedAt"], weekday=pub.strftime("%a"), hour_utc=pub.hour,
                               days=round(days, 2), secs=secs, short=secs <= 180,
                               views=int(st.get("viewCount", 0) or 0), likes=int(st.get("likeCount", 0) or 0),
                               comments=int(st.get("commentCount", 0) or 0),
                               cats="|".join(classify(sn["title"], desc)), chapters=json.dumps(chapters(desc)),
                               sponsors="|".join(sorted({m.group(1).strip(" .") for m in SPONSOR_RX.finditer(desc)} - SPONSOR_STOP - {sn["channelTitle"]})),
                               **title_feats(sn["title"])))
    print("videos", len(videos), "units", yt.units)
    # ---------------- keep only channels that are really in the money niche and in English
    keep = set()
    for cid in list(chans):
        ts = [v["title"] for v in videos if v["cid"] == cid]
        if not ts:
            continue
        fin = sum(bool(FIN_RX.search(t)) for t in ts) / len(ts)
        nonascii = sum(sum(ord(ch) > 591 for ch in t) / max(len(t), 1) > 0.15 for t in ts) / len(ts)
        chans[cid]["niche_score"] = round(fin, 2)
        if fin >= 0.4 and nonascii < 0.2:
            keep.add(cid)
    chans = {k: v for k, v in chans.items() if k in keep}
    videos = [v for v in videos if v["cid"] in keep]
    open(f"{a.out}/channel_ids.txt", "w").write("\n".join(chans))
    print("niche channels", len(chans), "niche videos", len(videos))

    # ---------------- outlier scores (vs channel median of its other long videos older than 3 days)
    by = defaultdict(list)
    for v in videos: by[(v["cid"], v["short"])].append(v)
    for (cid, short), vs in by.items():
        base = [x["views"] for x in vs if x["days"] >= 3] or [x["views"] for x in vs]
        med = statistics.median(base) if base else 0
        for v in vs:
            v["ch_median"] = int(med)
            v["outlier"] = round(v["views"] / med, 2) if med else 0
            v["vpd"] = round(v["views"] / v["days"], 1)
            v["eng"] = round((v["likes"] + 3 * v["comments"]) / max(v["views"], 1) * 100, 2)
            v["subs"] = chans.get(cid, {}).get("subs", 0)

    # ---------------- velocity from history
    hist_f = f"{a.out}/history.jsonl"
    prev = {}
    if os.path.exists(hist_f):
        lines = [l for l in open(hist_f) if l.strip()]
        if lines:
            prev = json.loads(lines[-1]).get("views", {})
    for v in videos:
        v["delta_since_last"] = v["views"] - prev[v["id"]] if v["id"] in prev else ""
    with open(hist_f, "a") as f:
        f.write(json.dumps(dict(t=NOW.isoformat(), views={v["id"]: v["views"] for v in videos})) + "\n")

    # ---------------- thumbnails colors for the viral long videos
    viral = sorted([v for v in videos if not v["short"] and v["outlier"] >= 3 and v["views"] >= 20000],
                   key=lambda v: -v["outlier"])[:60]
    for v in viral:
        v["thumb_colors"] = "|".join(color_name(c) for c in thumb_colors(v["id"], ses))

    # ---------------- write CSVs
    keys = ["id", "cid", "channel", "subs", "title", "published", "weekday", "hour_utc", "days", "secs", "short", "views",
            "ch_median", "outlier", "vpd", "delta_since_last", "likes", "comments", "eng", "cats", "words", "chars",
            "has_number", "has_dollar", "question", "why_how", "caps_words", "colon_pipe", "chapters", "sponsors", "thumb_colors"]
    with open(f"{a.out}/videos.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore"); w.writeheader(); w.writerows(videos)
    for cid, c in chans.items():
        vs = [v for v in videos if v["cid"] == cid and not v["short"]]
        c["long_median_views"] = int(statistics.median([v["views"] for v in vs])) if vs else 0
        c["recent_long"] = len(vs)
        c["top_cats"] = "|".join(k for k, _ in Counter(x for v in vs for x in v["cats"].split("|")).most_common(2))
    with open(f"{a.out}/channels.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(next(iter(chans.values())).keys()) if chans else ["cid"]); w.writeheader(); w.writerows(chans.values())
    spons = Counter(s for v in videos for s in v["sponsors"].split("|") if s)
    sp_ch = defaultdict(set)
    for v in videos:
        for s in v["sponsors"].split("|"):
            if s: sp_ch[s].add(v["channel"])
    with open(f"{a.out}/sponsors.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["brand", "mentions", "channels"])
        for s, n in spons.most_common(): w.writerow([s, n, "; ".join(sorted(sp_ch[s]))[:300]])

    # ---------------- report
    longs = [v for v in videos if not v["short"] and v["days"] >= 2]
    vir = [v for v in longs if v["outlier"] >= 3]
    flop = [v for v in longs if v["outlier"] <= 0.3 and v["days"] >= 7]
    L = [f"# Lex Niche Radar — {NOW:%Y-%m-%d %H:%M} UTC", "",
         f"Channels tracked: **{len(chans)}** (English, US/UK/EU, ≥{a.min_subs:,} subs) · videos analysed: **{len(videos)}** "
         f"(long {sum(1 for v in videos if not v['short'])}, shorts {sum(1 for v in videos if v['short'])}) · API units used: {yt.units}", ""]
    L += ["## Content type: how often it goes viral (long videos, outlier ≥3× channel median)", "",
          "| Type | Videos | Viral % | Median outlier | Median length |", "|---|---:|---:|---:|---:|"]
    for k in list(CATS) + ["other"]:
        vs = [v for v in longs if k in v["cats"].split("|")]
        if len(vs) < 5: continue
        L.append(f"| {k} | {len(vs)} | {100 * sum(v['outlier'] >= 3 for v in vs) / len(vs):.0f}% | "
                 f"{statistics.median(v['outlier'] for v in vs):.2f} | {statistics.median(v['secs'] for v in vs) / 60:.1f} min |")
    L += ["", "## Top 30 viral long videos (outlier)", "", "| × | Views | Channel (subs) | Title | Len | Type |", "|---:|---:|---|---|---:|---|"]
    for v in sorted(vir, key=lambda v: -v["outlier"])[:30]:
        L.append(f"| {v['outlier']:.1f} | {v['views']:,} | {v['channel']} ({v['subs']:,}) | {v['title'].replace('|', '/')} | "
                 f"{v['secs'] // 60}:{v['secs'] % 60:02d} | {v['cats']} |")
    if vir:
        def share(key): return 100 * sum(1 for v in vir if v[key]) / len(vir)
        def share_all(key): return 100 * sum(1 for v in longs if v[key]) / max(len(longs), 1)
        L += ["", "## Title formula (viral vs all long videos)", "",
              f"- Median words: viral **{statistics.median(v['words'] for v in vir):.0f}** vs all {statistics.median(v['words'] for v in longs):.0f}",
              f"- Has a number: viral {share('has_number'):.0f}% vs all {share_all('has_number'):.0f}%",
              f"- Has $: viral {share('has_dollar'):.0f}% vs all {share_all('has_dollar'):.0f}%",
              f"- Starts with Why/How/What/Who: viral {share('why_how'):.0f}% vs all {share_all('why_how'):.0f}%",
              f"- Question mark: viral {share('question'):.0f}% vs all {share_all('question'):.0f}%"]
        stop = set("the a an of to in on and or is are was for with how why what who this that it its your you i my we".split())
        wc = Counter(w for v in vir for w in re.findall(r"[a-z$0-9']+", v["title"].lower()) if w not in stop and len(w) > 2)
        L += ["", "Words that repeat in viral titles: " + ", ".join(f"{w} ({n})" for w, n in wc.most_common(25))]
        L += ["", "## Length that wins (viral long videos)", ""]
        for lo, hi in [(3, 8), (8, 12), (12, 20), (20, 40), (40, 999)]:
            n = sum(1 for v in vir if lo * 60 <= v["secs"] < hi * 60)
            tot = sum(1 for v in longs if lo * 60 <= v["secs"] < hi * 60)
            if tot: L.append(f"- {lo}–{hi if hi < 999 else '∞'} min: {n} viral of {tot} ({100 * n / tot:.0f}%)")
        L += ["", "## Publish day / hour (UTC) of viral videos", "",
              "Days: " + ", ".join(f"{d} {n}" for d, n in Counter(v["weekday"] for v in vir).most_common()),
              "Hours UTC: " + ", ".join(f"{h}:00 ({n})" for h, n in Counter(v["hour_utc"] for v in vir).most_common(6))]
        cols = Counter(c for v in viral for c in v.get("thumb_colors", "").split("|")[:2] if c)
        L += ["", "## Thumbnail colours of viral videos (2 dominant)", "", ", ".join(f"{c} {n}" for c, n in cols.most_common())]
        chs = [v for v in vir if json.loads(v["chapters"])]
        if chs:
            L += ["", "## Structure (from public chapters of viral videos)", ""]
            for v in chs[:8]:
                ch = json.loads(v["chapters"])
                L.append(f"- **{v['title']}** ({v['secs'] // 60} min): " + " → ".join(f"{s // 60}:{s % 60:02d} {t}" for s, t in ch[:9]))
    L += ["", "## Fastest right now (views/day, long, < 7 days old)", ""]
    for v in sorted([v for v in videos if not v["short"] and v["days"] < 7], key=lambda v: -v["vpd"])[:15]:
        L.append(f"- {v['vpd']:,.0f}/day · {v['channel']} — {v['title']}")
    L += ["", "## Flops to avoid (≤0.3× channel median, >7 days)", ""]
    for v in sorted(flop, key=lambda v: v["outlier"])[:10]:
        L.append(f"- {v['outlier']:.2f}× · {v['channel']} — {v['title']}")
    L += ["", "## Sponsors seen in niche descriptions", ""]
    for s, n in spons.most_common(25):
        L.append(f"- {s}: {n} mentions · {', '.join(sorted(sp_ch[s])[:5])}")
    L += ["", "## Biggest channels tracked", ""]
    for c in list(chans.values())[:40]:
        L.append(f"- {c['name']} ({c['country']}) · {c['subs']:,} subs · long median {c['long_median_views']:,} · {c['top_cats']}")
    open(f"{a.out}/report.md", "w").write("\n".join(L))
    print("done. units", yt.units)


if __name__ == "__main__":
    main()
