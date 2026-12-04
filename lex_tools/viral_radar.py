"""Viral Radar: what the US money audience is watching right now, and what we should make.
  python -m lex_tools.viral_radar --out viral_radar [--nq 90 --days 120 --cap 600 --watch 120 --thumbs 150]
1. YouTube Data API: up to NQ searches (US, English, long videos, last DAYS days, by view count + recent) over a wide
   list of US money topics -> thousands of videos -> their channels.
2. Every channel: creation date, subs, country, last 50 uploads -> median views; every video gets an outlier score
   (views / channel median) and views per day.
3. Gemini (text): sorts all titles into formats + topics; stats per format/topic (median views, hit rate, new channels).
4. Gemini (video): watches the first 2 min of the top outliers (hook, story, visuals, why it works, weak spots) and
   reads thumbnails.
5. Gemini writes the final report: what the US watches, which formats/topics win, fastest new channels, title/thumbnail/
   hook formulas, mistakes to avoid, and 15 topic ideas for The Detective Lex. Writes report.md, videos.csv, channels.csv.
"""
from __future__ import annotations
import argparse, base64, collections, csv, datetime as dt, json, os, re, statistics as st, time
from concurrent.futures import ThreadPoolExecutor
import requests
from .channel_analyzer import yt, dur
from .style_scout import gem

Q = ["how this business makes money", "economics of owning a", "how much does a owner make", "business explained animated",
     "why is everything so expensive", "inflation explained", "housing market crash", "should you rent or buy", "mortgage rates explained",
     "credit card debt trap", "how credit scores work", "minimum payment trap", "car loan trap", "why americans are broke",
     "middle class disappearing", "cost of living crisis", "how banks make money", "how the federal reserve works", "national debt explained",
     "how to invest for beginners", "index funds explained", "stock market crash explained", "retirement savings mistake", "401k explained",
     "social security explained", "tax tricks the rich use", "how billionaires avoid taxes", "how rich people think about money",
     "money habits keeping you poor", "frugal living", "side hustle that actually works", "passive income truth", "the real cost of",
     "hidden fees", "subscription trap", "how companies trick you", "pricing psychology", "why stores", "how costco makes money",
     "how walmart makes money", "how amazon makes money", "how mcdonalds makes money", "how airlines make money", "how casinos make money",
     "how insurance companies make money", "how gas stations make money", "laundromat business", "food truck business", "car wash business",
     "vending machine business", "dollar store business model", "why fast food is so expensive", "rise and fall of", "what happened to",
     "company documentary", "business case study", "billionaire life story", "warren buffett", "tariffs explained", "recession explained",
     "student loans explained", "health care costs america", "why rent is so high", "home insurance crisis", "property tax explained",
     "economics explained", "how money works", "the truth about money", "personal finance animated", "money mistakes in your 20s",
     "how to save money", "budgeting explained", "emergency fund", "net worth by age", "average american salary", "paycheck to paycheck",
     "crypto explained", "gold price explained", "real estate investing truth", "landlord business", "why groceries are so expensive",
     "shrinkflation", "buy now pay later", "debt collection secrets", "bank account mistakes", "high yield savings", "wealth gap america"]
WATCH = """You are a top YouTube strategist for US money/finance content. Watch these first 2 minutes. Compact English, exact headings:
**FORMAT**: one of [business economics / how X makes money | money explainer | personal finance advice/tips | news & current events | biography/company history | investing/markets | lifestyle/frugal | other] + style (animated 2D, AI images+pans, AI video, talking head, stock footage, screen/charts, mixed with %).
**HOOK (0-15s)**: what is said and shown, and the technique (paradox, scene, number, question, stakes).
**STORY**: how the first 2 minutes are structured, rehooks.
**VISUAL QUALITY**: 1-10 and why; shot length; character?
**VOICE**: human/AI, accent, tone.
**WHY IT WORKS**: 3 reasons.
**WEAK SPOTS**: what they do badly that a better channel could beat."""
THUMB = "Describe this thumbnail in one line each: LAYOUT; TEXT (exact words, count); COLOURS; ELEMENTS (face/character/object/money/arrows, illustration or photo); CURIOSITY TRICK."
CLASSIFY = """For each numbered YouTube title below (US money niche), return ONLY JSON lines: {"i": number, "format": one of
["business_economics", "money_explainer", "personal_finance_tips", "news_current", "biography_company_history", "investing_markets",
"lifestyle_frugal", "other"], "topic": 2-4 word topic, "hook_type": one of ["paradox", "question", "number", "story", "warning", "how_to", "list", "other"]}.
Titles:
"""


MONEY = re.compile(r"money|\\$|dollar|price|cost|rich|broke|debt|loan|bank|tax|invest|stock|market|econom|business|income|salary|wage|rent|mortgage|house|housing|inflation|tariff|billion|million|profit|company|crypto|bitcoin|budget|retire|insurance|credit", re.I)


def iso(d): return d.strftime("%Y-%m-%dT%H:%M:%SZ")


CACHE = "lex_tools/radar_search_cache.json"


def search_all(nq, days):
    since = iso(dt.datetime.utcnow() - dt.timedelta(days=days))
    try: vids = json.load(open(CACHE))
    except Exception: vids = {}
    week = str(dt.date.today() - dt.timedelta(days=7))
    done = {v["q"] for v in vids.values() if v.get("d", "") >= week}
    for i, q in enumerate(Q[:nq]):
        if q in done: continue
        order = "viewCount" if i % 4 else "relevance"
        r = yt("search", part="snippet", q=q, type="video", maxResults=50, order=order, regionCode="US", relevanceLanguage="en",
               videoDuration="medium" if i % 3 == 0 else "long", publishedAfter=since)
        for it in r.get("items", []):
            vids[it["id"]["videoId"]] = {"q": q, "ch": it["snippet"]["channelId"], "d": str(dt.date.today())}
        print(f"search {i+1}/{nq} {q!r}: total videos {len(vids)}", flush=True)
        json.dump(vids, open(CACHE, "w"))
        if not r: print("search quota reached, continuing with cache + seeds", flush=True); break
    return vids


def seed_and_trending():
    chans, vids = set(), {}
    for h in [x.strip() for x in open("lex_tools/radar_seeds.txt") if x.strip()]:
        it = yt("channels", part="id", forHandle=h).get("items")
        if it: chans.add(it[0]["id"])
    for cat in ("22", "24", "25", "27", "28"):
        tok = None
        for _ in range(4):
            r = yt("videos", part="snippet", chart="mostPopular", regionCode="US", videoCategoryId=cat, maxResults=50, **({"pageToken": tok} if tok else {}))
            for it in r.get("items", []):
                if MONEY.search(it["snippet"]["title"] + " " + it["snippet"].get("description", "")[:200]):
                    vids.setdefault(it["id"], {"q": "trending:" + cat, "ch": it["snippet"]["channelId"]})
            tok = r.get("nextPageToken")
            if not tok: break
    print("seed channels", len(chans), "trending videos", len(vids), flush=True)
    return chans, vids


def chunks(a, n):
    for i in range(0, len(a), n): yield a[i:i + n]


def video_stats(ids):
    out = {}
    for c in chunks(list(ids), 50):
        for it in yt("videos", part="snippet,statistics,contentDetails", id=",".join(c)).get("items", []):
            sn = it["snippet"]; s = it["statistics"]
            out[it["id"]] = {"id": it["id"], "ch": sn["channelId"], "channel": sn["channelTitle"], "title": sn["title"],
                             "desc": sn.get("description", "")[:300].replace("\n", " "), "pub": sn["publishedAt"][:10],
                             "views": int(s.get("viewCount", 0) or 0), "likes": int(s.get("likeCount", 0) or 0),
                             "comments": int(s.get("commentCount", 0) or 0), "dur": dur(it.get("contentDetails", {}).get("duration", "")),
                             "lang": sn.get("defaultAudioLanguage", sn.get("defaultLanguage", "")),
                             "thumb": (sn.get("thumbnails", {}).get("maxres") or sn.get("thumbnails", {}).get("high") or {}).get("url", "")}
    return out


def english(t): return sum(c.isascii() for c in t) / max(1, len(t)) > 0.9


def main():
    ap = argparse.ArgumentParser()
    for k, v in [("out", "viral_radar"), ("nq", 90), ("days", 120), ("cap", 600), ("watch", 120), ("thumbs", 150)]: ap.add_argument("--" + k, default=v, type=type(v))
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); today = dt.date.today()
    found = search_all(a.nq, a.days)
    seeds, trend = seed_and_trending(); found.update(trend)
    V = video_stats(found.keys())
    V = {k: v for k, v in V.items() if v["dur"] >= 240 and english(v["title"])}
    print("long English videos:", len(V), flush=True)
    # channels: most frequent first, capped
    cnt = collections.Counter(v["ch"] for v in V.values()); chans = list(seeds) + [c for c, _ in cnt.most_common() if c not in seeds]; chans = chans[:a.cap]
    C = {}
    for c in chunks(chans, 50):
        for it in yt("channels", part="snippet,statistics,contentDetails", id=",".join(c)).get("items", []):
            sn, s = it["snippet"], it["statistics"]
            C[it["id"]] = {"id": it["id"], "title": sn["title"], "created": sn["publishedAt"][:10], "country": sn.get("country", ""),
                           "subs": int(s.get("subscriberCount", 0) or 0), "videos": int(s.get("videoCount", 0) or 0),
                           "views": int(s.get("viewCount", 0) or 0), "uploads": it["contentDetails"]["relatedPlaylists"]["uploads"]}
    C = {k: c for k, c in C.items() if c["country"] in ("US", "", "CA", "GB", "AU")}
    print("channels:", len(C), flush=True)
    # last 50 uploads per channel -> median views (long videos only)
    def chan_median(c):
        pl = yt("playlistItems", part="contentDetails", playlistId=c["uploads"], maxResults=50)
        ids = [x["contentDetails"]["videoId"] for x in pl.get("items", [])]
        vs = video_stats(ids) if ids else {}
        longs = [v for v in vs.values() if v["dur"] >= 240]
        c["median"] = int(st.median([v["views"] for v in longs])) if longs else 0
        c["n_long"] = len(longs); c["avg_len_min"] = round(st.mean([v["dur"] for v in longs]) / 60, 1) if longs else 0
        if len(longs) >= 2:
            ds = sorted(dt.date.fromisoformat(v["pub"]) for v in longs); span = max(1, (ds[-1] - ds[0]).days)
            c["uploads_per_week"] = round((len(longs) - 1) / span * 7, 2)
        else: c["uploads_per_week"] = 0
        return vs
    with ThreadPoolExecutor(6) as ex:
        for vs in ex.map(chan_median, list(C.values())):
            for k, v in vs.items():
                if v["dur"] >= 240 and english(v["title"]) and k not in V: V[k] = v
    for v in V.values():
        c = C.get(v["ch"]); age = max(1, (today - dt.date.fromisoformat(v["pub"])).days)
        v["age_days"] = age; v["views_per_day"] = round(v["views"] / age)
        v["outlier"] = round(v["views"] / max(1, c["median"]), 2) if c and c.get("median") else 0
        v["subs"] = c["subs"] if c else 0; v["ch_created"] = c["created"] if c else ""
    V = {k: v for k, v in V.items() if v["ch"] in C and v["age_days"] <= a.days * 2}
    vl = sorted(V.values(), key=lambda v: -v["views"])
    print("videos in study:", len(vl), flush=True)
    # classify all titles with Gemini (text)
    for c in chunks(vl, 150):
        txt = "\n".join(f"{i}. {v['title']}" for i, v in enumerate(c))
        r = gem([], CLASSIFY + txt, low=False) or ""
        for ln in r.splitlines():
            m = re.search(r"\{.*\}", ln)
            if not m: continue
            try: j = json.loads(m.group(0)); v = c[int(j["i"])]; v.update(format=j.get("format", "other"), topic=j.get("topic", ""), hook_type=j.get("hook_type", "other"))
            except Exception: pass
        time.sleep(3)
    for v in vl: v.setdefault("format", "other"); v.setdefault("topic", ""); v.setdefault("hook_type", "other")
    # stats per format
    def summ(group):
        vs = [v["views"] for v in group]; outs = [v["outlier"] for v in group]
        return {"videos": len(group), "median_views": int(st.median(vs)) if vs else 0, "hits_1M": sum(x >= 1e6 for x in vs),
                "hits_100k": sum(x >= 1e5 for x in vs), "outlier_x3_share": round(sum(o >= 3 for o in outs) / max(1, len(outs)), 2),
                "median_len_min": round(st.median([v["dur"] for v in group]) / 60, 1) if group else 0}
    by_fmt = {f: summ([v for v in vl if v["format"] == f]) for f in sorted({v["format"] for v in vl})}
    by_hook = {h: summ([v for v in vl if v["hook_type"] == h]) for h in sorted({v["hook_type"] for v in vl})}
    topics = collections.defaultdict(list)
    for v in vl: topics[v["topic"].lower()].append(v)
    top_topics = sorted(((t, summ(g)) for t, g in topics.items() if len(g) >= 3), key=lambda x: -x[1]["median_views"])[:40]
    new_ch = sorted([c for c in C.values() if c["created"] >= str(today - dt.timedelta(days=540)) and c.get("median", 0) > 0],
                    key=lambda c: -c["median"])[:30]
    # watch top outliers (prefer recent + big)
    cand = sorted([v for v in vl if v["views"] >= 50_000], key=lambda v: -(min(v["outlier"], 50) * (v["views_per_day"] ** 0.5)))
    picked, seen = [], collections.Counter()
    for v in cand:
        if seen[v["ch"]] >= 2: continue
        picked.append(v); seen[v["ch"]] += 1
        if len(picked) >= a.watch: break
    def watch(v):
        part = {"file_data": {"file_uri": f"https://www.youtube.com/watch?v={v['id']}"}, "videoMetadata": {"startOffset": "0s", "endOffset": "120s"}}
        v["watch"] = gem([part], WATCH) or ""
        return v
    with ThreadPoolExecutor(3) as ex: list(ex.map(watch, picked))
    def thumb(v):
        try: b = requests.get(v["thumb"], timeout=20).content
        except requests.RequestException: return v
        v["thumb_note"] = gem([{"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(b).decode()}}], THUMB) or ""
        return v
    with ThreadPoolExecutor(3) as ex: list(ex.map(thumb, [v for v in sorted(vl, key=lambda v: -v["outlier"]) if v["thumb"]][:a.thumbs]))
    # write data
    keys = ["id", "channel", "title", "format", "topic", "hook_type", "views", "views_per_day", "outlier", "dur", "pub", "age_days", "subs", "ch_created", "likes", "comments", "desc"]
    with open(f"{a.out}/videos.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore"); w.writeheader(); w.writerows(vl)
    ck = ["title", "id", "created", "country", "subs", "videos", "views", "median", "n_long", "avg_len_min", "uploads_per_week"]
    with open(f"{a.out}/channels.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ck, extrasaction="ignore"); w.writeheader(); w.writerows(sorted(C.values(), key=lambda c: -c.get("median", 0)))
    data = {"by_format": by_fmt, "by_hook": by_hook, "top_topics": top_topics,
            "new_channels": [{k: c[k] for k in ("title", "created", "subs", "median", "uploads_per_week", "avg_len_min")} for c in new_ch],
            "top_outliers": [{k: v.get(k) for k in ("channel", "title", "views", "outlier", "views_per_day", "format", "topic", "pub", "subs")} for v in sorted(vl, key=lambda v: -v["outlier"])[:80]],
            "watched": [{k: v.get(k) for k in ("channel", "title", "views", "outlier", "format", "watch", "thumb_note")} for v in picked],
            "thumbs": [{"title": v["title"], "views": v["views"], "outlier": v["outlier"], "note": v.get("thumb_note")} for v in vl if v.get("thumb_note")]}
    json.dump(data, open(f"{a.out}/data.json", "w"), indent=1)
    md = [f"# Viral Radar — US money niche ({today}, last {a.days} days)",
          f"Videos studied: {len(vl)} long English videos from {len(C)} channels; Gemini watched {len(picked)}; thumbnails read {len(data['thumbs'])}.", "",
          "## Formats", "| Format | Videos | Median views | 100K+ | 1M+ | Outlier ≥3x share | Median length |", "|---|---|---|---|---|---|---|"]
    md += [f"| {f} | {s['videos']} | {s['median_views']:,} | {s['hits_100k']} | {s['hits_1M']} | {s['outlier_x3_share']} | {s['median_len_min']} min |" for f, s in sorted(by_fmt.items(), key=lambda x: -x[1]['median_views'])]
    md += ["", "## Hook types", "| Hook | Videos | Median views | Outlier ≥3x share |", "|---|---|---|---|"]
    md += [f"| {h} | {s['videos']} | {s['median_views']:,} | {s['outlier_x3_share']} |" for h, s in sorted(by_hook.items(), key=lambda x: -x[1]['median_views'])]
    md += ["", "## Top topics (3+ videos)", "| Topic | Videos | Median views | 1M+ |", "|---|---|---|---|"] + [f"| {t} | {s['videos']} | {s['median_views']:,} | {s['hits_1M']} |" for t, s in top_topics]
    md += ["", "## Fast new channels (created in last 18 months)", "| Channel | Created | Subs | Median views | Uploads/week | Avg length |", "|---|---|---|---|---|---|"]
    md += [f"| {c['title']} | {c['created']} | {c['subs']:,} | {c['median']:,} | {c['uploads_per_week']} | {c['avg_len_min']} min |" for c in new_ch]
    md += ["", "## Top outlier videos", "| Channel | Title | Views | x channel median | Views/day | Format |", "|---|---|---|---|---|---|"]
    md += [f"| {v['channel']} | {v['title']} | {v['views']:,} | {v['outlier']} | {v['views_per_day']:,} | {v['format']} |" for v in data["top_outliers"][:50]]
    syn = gem([], "You are the head strategist for 'The Detective Lex', a new US money/finance YouTube channel: an animated lynx detective "
              "investigates everyday money mysteries (illustrated living world, 2D animation clips, motion graphics only on numbers, named "
              "sources, 'Your Move' action steps, 10-14 min, weekly). Using the data below about what US viewers watch now, write (English, "
              "specific, cite numbers from the data): 1) What US money viewers watch most right now and what is rising; 2) Best formats for a new "
              "channel (median, hit rate, new-channel success), and formats to avoid; 3) Winning title formulas with real examples; 4) Thumbnail "
              "formula; 5) Hook formula; 6) Common mistakes of these channels we must avoid; 7) What would make our channel clearly better; "
              "8) 15 specific video topics for Lex ranked by expected performance, each with a working title and why. DATA:\n"
              + json.dumps({k: data[k] for k in ("by_format", "by_hook", "top_topics", "new_channels", "top_outliers")})[:40000]
              + "\nWATCH NOTES:\n" + json.dumps([{**w, "watch": (w.get("watch") or "")[:700], "thumb_note": (w.get("thumb_note") or "")[:250]} for w in data["watched"]])[:45000], low=False)
    md += ["", "## Strategy (Gemini synthesis)", syn or "(synthesis failed)", "", "## Watch notes"]
    md += [f"### {v['channel']} — {v['title']} ({v['views']:,} views, {v['outlier']}x)\n{v.get('watch','')}\n**Thumbnail:** {v.get('thumb_note','')}\n" for v in picked]
    open(f"{a.out}/report.md", "w").write("\n".join(md))
    print("done", len(vl), "videos", len(C), "channels", flush=True)


if __name__ == "__main__":
    main()
